"""
Visualization Module

This module provides functions for visualizing topic models and their results.
"""

from typing import List, Union, Optional
import numpy as np
import pandas as pd
import datamapplot
from matplotlib.figure import Figure
from umap import UMAP


def visualize_document_datamap(
    topic_model,
    docs: List[str],
    topics: Optional[List[int]] = None,
    embeddings: Optional[np.ndarray] = None,
    reduced_embeddings: Optional[np.ndarray] = None,
    custom_labels: Union[bool, str] = False,
    title: str = "Documents and Topics",
    sub_title: Optional[str] = None,
    width: int = 1200,
    height: int = 750,
    interactive: bool = False,
    enable_search: bool = False,
    topic_prefix: bool = False,
    min_topic_size: int = 50,
    datamap_kwds: Optional[dict] = None,
    int_datamap_kwds: Optional[dict] = None,
) -> Figure:
    """
    Visualize documents and their topics in 2D using DataMapPlot.
    
    This function creates either a static or interactive visualization of documents
    in a 2D space, colored by their topic assignments. Topics below a minimum
    size threshold are labeled as "Unlabelled".
    
    Args:
        topic_model: A fitted BERTopic instance
        docs: The documents used when fitting the model
        topics: Optional selection of specific topics to visualize. 
                Documents not in these topics will be shown as unlabelled.
        embeddings: The embeddings of all documents in `docs`
        reduced_embeddings: The 2D reduced embeddings of all documents
        custom_labels: Whether to use custom topic labels. Can be:
                      - False: Use default labels
                      - True: Use custom labels from topic_model.set_topic_labels()
                      - str: Use labels from specific aspect (e.g., "Aspect1")
        title: Title of the plot (not used in current implementation)
        sub_title: Subtitle for the plot
        width: Width of the figure in pixels
        height: Height of the figure in pixels
        interactive: Whether to create an interactive plot
        enable_search: Enable search in interactive plot (only if interactive=True)
        topic_prefix: Add "Topic-N:" prefix to topic labels
        min_topic_size: Minimum number of documents for a topic to be labeled (default: 50)
        datamap_kwds: Additional arguments for datamapplot.create_plot()
        int_datamap_kwds: Additional arguments for datamapplot.create_interactive_plot()
        
    Returns:
        Matplotlib Figure object (static) or HTML figure (interactive)
    """
    if datamap_kwds is None:
        datamap_kwds = {}
    if int_datamap_kwds is None:
        int_datamap_kwds = {}
    
    # Get topic assignments
    topic_per_doc = topic_model.topics_
    
    # Create DataFrame
    df = pd.DataFrame({
        "topic": np.array(topic_per_doc),
        "doc": docs
    })
    
    # Extract or compute embeddings
    if embeddings is None and reduced_embeddings is None:
        embeddings_to_reduce = topic_model._extract_embeddings(
            df.doc.to_list(), 
            method="document"
        )
    else:
        embeddings_to_reduce = embeddings
    
    # Reduce to 2D if not already done
    if reduced_embeddings is None:
        try:
            umap_model = UMAP(
                n_neighbors=15,
                n_components=2,
                min_dist=0.15,
                metric="cosine"
            ).fit(embeddings_to_reduce)
            embeddings_2d = umap_model.embedding_
        except (ImportError, ModuleNotFoundError):
            raise ModuleNotFoundError(
                "UMAP is required if embeddings are not already 2D. "
                "Install it with: pip install umap-learn"
            )
    else:
        embeddings_2d = reduced_embeddings
    
    # Get unique topics
    unique_topics = set(topic_per_doc)
    
    # Generate topic labels
    topic_name_mapping = _generate_topic_labels(
        topic_model,
        unique_topics,
        custom_labels,
        topic_prefix
    )
    
    # Filter topics by minimum size
    valid_topics = _filter_topics_by_size(df, min_topic_size, topics)
    
    # Mark small topics as unlabelled
    for topic_num in topic_name_mapping:
        if topic_num not in valid_topics:
            topic_name_mapping[topic_num] = "Unlabelled"
    
    # Map topic names to documents
    named_topic_per_doc = pd.Series(topic_per_doc).map(topic_name_mapping).values
    
    # Create visualization
    if interactive:
        figure = datamapplot.create_interactive_plot(
            embeddings_2d,
            named_topic_per_doc,
            hover_text=docs,
            enable_search=enable_search,
            width=width,
            height=height,
            **int_datamap_kwds,
        )
    else:
        figure = _create_static_plot(
            embeddings_2d,
            named_topic_per_doc,
            sub_title,
            width,
            height,
            datamap_kwds
        )
    
    return figure


def _generate_topic_labels(
    topic_model,
    unique_topics: set,
    custom_labels: Union[bool, str],
    topic_prefix: bool
) -> dict:
    """
    Generate topic labels based on keywords or custom labels.
    
    Args:
        topic_model: Fitted BERTopic model
        unique_topics: Set of unique topic IDs
        custom_labels: Custom label configuration
        topic_prefix: Whether to add topic number prefix
        
    Returns:
        Dictionary mapping topic IDs to label strings
    """
    if isinstance(custom_labels, str):
        # Use aspect-based labels
        names = [
            [[str(topic), None]] + topic_model.topic_aspects_[custom_labels][topic]
            for topic in unique_topics
        ]
        names = [" ".join([label[0] for label in labels[:4]]) for labels in names]
        names = [label if len(label) < 30 else label[:27] + "..." for label in names]
    elif topic_model.custom_labels_ is not None and custom_labels:
        # Use pre-set custom labels
        names = [
            topic_model.custom_labels_[topic + topic_model._outliers]
            for topic in unique_topics
        ]
    else:
        # Use keyword-based labels
        if topic_prefix:
            names = [
                f"Topic-{topic}: " + " ".join([word for word, _ in topic_model.get_topic(topic)][:3])
                for topic in unique_topics
            ]
        else:
            names = [
                " ".join([word for word, _ in topic_model.get_topic(topic)][:3])
                for topic in unique_topics
            ]
    
    # Create mapping
    topic_name_mapping = {
        topic_num: topic_name
        for topic_num, topic_name in zip(unique_topics, names)
    }
    topic_name_mapping[-1] = "Unlabelled"
    
    return topic_name_mapping


def _filter_topics_by_size(
    df: pd.DataFrame,
    min_topic_size: int,
    selected_topics: Optional[List[int]] = None
) -> set:
    """
    Filter topics based on minimum size and optional selection.
    
    Args:
        df: DataFrame with 'topic' column
        min_topic_size: Minimum number of documents required
        selected_topics: Optional list of topics to include
        
    Returns:
        Set of valid topic IDs
    """
    topic_counts = df["topic"].value_counts()
    valid_topics = set(topic_counts[topic_counts >= min_topic_size].index)
    
    if selected_topics is not None:
        valid_topics = valid_topics.intersection(set(selected_topics))
    
    return valid_topics


def _create_static_plot(
    embeddings_2d: np.ndarray,
    named_topic_per_doc: np.ndarray,
    sub_title: Optional[str],
    width: int,
    height: int,
    datamap_kwds: dict
) -> Figure:
    """
    Create a static DataMapPlot visualization.
    
    Args:
        embeddings_2d: 2D embeddings array
        named_topic_per_doc: Array of topic names for each document
        sub_title: Subtitle for the plot
        width: Figure width in pixels
        height: Figure height in pixels
        datamap_kwds: Additional keyword arguments
        
    Returns:
        Matplotlib Figure object
    """
    figure, ax = datamapplot.create_plot(
        embeddings_2d,
        named_topic_per_doc,
        figsize=(width / 100, height / 100),
        dpi=100,
        title="",
        sub_title=sub_title,
        label_linespacing=1.25,
        label_over_points=True,
        point_size=2,
        color_label_text=False,
        dynamic_label_size=True,
        max_font_size=16,
        min_font_size=9,
        dynamic_label_size_scaling_factor=0.5,
        **datamap_kwds,
    )
    
    # Remove spines
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    # Color unlabelled points grey
    labels = np.array(named_topic_per_doc)
    for coll in ax.collections:
        colors = coll.get_facecolors()
        if len(colors) == len(labels):
            mask = labels == "Unlabelled"
            colors[mask] = [0.7, 0.7, 0.7, 1.0]  # Light grey RGBA
            coll.set_facecolors(colors)
    
    return figure
