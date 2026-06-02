# This file analyzes the frequency of use when users @grok on X based on LLM-classification

#---------- Load data------------#  
taxonomy_classification_df <- read_csv(
  "../../new_data/gemini2_5_pro_use_classification.csv.gz")


roles_df <- read_csv("../../new_data/gemini3_pro_roles_classification.csv.gz") %>% 
  dplyr::select(triplet_id, grok_call_id, Roles)


# --------- Preprocess----------# 
taxonomy_binary <- taxonomy_classification_df %>%
  dplyr::select(triplet_id, gemini_pro_Category, grok_call_id) %>%
  mutate(
    `Prompt Grok for Creative and Generative Interactions` = 
      ifelse(str_detect(gemini_pro_Category, "Prompt Grok for Creative and Generative Interactions"), 1, 0),
    `General Information-Seeking` = 
      ifelse(str_detect(gemini_pro_Category, "General Information-Seeking"), 1, 0),
    `Debate with Grok` = 
      ifelse(str_detect(gemini_pro_Category, "Debate with Grok"), 1, 0),
    `Fact-checking` = 
      ifelse(str_detect(gemini_pro_Category, "Fact-checking"), 1, 0),
    `Opinion and Advisory Use` = 
      ifelse(str_detect(gemini_pro_Category, "Opinion and Advisory Use"), 1, 0),
    `Other` = 
      ifelse(str_detect(gemini_pro_Category, "Other"), 1, 0),
    `Support one's argument` = 
      ifelse(str_detect(gemini_pro_Category, "Support one's argument"), 1, 0),
    `Ask Grok information about X Platform or Users` = 
      ifelse(str_detect(gemini_pro_Category, "Ask Grok information about X Platform or Users"), 1, 0),
    `Asking Grok Questions About Itself and About AI` = 
      ifelse(str_detect(gemini_pro_Category, "Asking Grok Questions About Itself and About AI"), 1, 0),
    `Positive Comments for Grok` = 
      ifelse(str_detect(gemini_pro_Category, "Positive Comments for Grok"), 1, 0),
    `Criticize Grok's Behaviors / Provide Negative Comments on Grok` = 
      ifelse(str_detect(gemini_pro_Category, "Criticize Grok's Behaviors / Provide Negative Comments on Grok"), 1, 0)
  )
  

plot_taxonomy_distribution <- function(taxonomy_binary) {
  total_n <- nrow(taxonomy_binary)
  taxonomy_binary_sum <- taxonomy_binary %>%
    dplyr::select(-triplet_id, -gemini_pro_Category, -grok_call_id) %>%
    summarise_all(sum, na.rm = TRUE) %>%
    pivot_longer(everything(), names_to = "Category", values_to = "Count") %>%
    arrange(desc(Count)) %>% 
    mutate(
      percent = round(Count / total_n, digits = 3) * 100,
      Category_clean = case_when(
        Category == "Prompt Grok for Creative and Generative Interactions" ~ 
          "Creative and\nGenerative Interactions",
        Category == "General Information-Seeking" ~ "General \nInformation-Seeking",
        Category == "Debate with Grok" ~ "Debate with Grok",
        Category == "Fact-checking" ~ "Fact-checking",
        Category == "Opinion and Advisory Use" ~ "Opinion and Advisory Use",
        Category == "Other" ~ "Other",
        Category == "Support one's argument" ~ "Support One's Argument",
        Category == "Ask Grok information about X Platform or Users" ~ 
          "Ask Grok information \nabout X Platform/User",
        Category == "Asking Grok Questions About Itself and About AI" ~ 
          "Ask Grok Questions About\nItself and AI",
        Category == "Positive Comments for Grok" ~ "Positive Comments for Grok",
        Category == "Criticize Grok's Behaviors / Provide Negative Comments on Grok" ~ 
          "Criticize Grok's Behaviors\n(Negative Comments)",
        TRUE ~ Category
      )
    )
  
  p <- taxonomy_binary_sum %>%
    ggplot(aes(x = reorder(Category_clean, percent), y = percent)) +
    geom_col(
      aes(fill = Category_clean),
      width = 0.7,
      show.legend = FALSE,
      color = "white",
      size = 0.3
    ) +
    scale_fill_manual(values = colors_song) +
    coord_flip() +
    theme_minimal() +
    theme(
      axis.title.y = element_blank(),
      axis.text.x = element_text(size = 22, color = "black"),
      axis.text.y = element_text(size = 22, color = "black", hjust = 1, margin = margin(r = 8)),
      axis.title.x = element_blank(),
      panel.grid.major.x = element_line(color = "grey90", size = 0.5),
      panel.grid.minor.x = element_blank(),
      panel.grid.major.y = element_blank(),
      panel.grid.minor.y = element_blank(),
      plot.margin = margin(10, 10, 10, 10)
    ) +
    scale_y_continuous(
      labels = function(x) paste0(x, "%"),
      expand = expansion(mult = c(0, 0.09)),
      breaks = pretty_breaks(n = 6)
    ) +
    geom_text(
      aes(label = paste0(round(percent, 1), "%")),
      hjust = -0.1,
      size = 7,
      color = "black"
    )
  
  return(p)
}
plot_taxonomy_distribution(taxonomy_binary)


#-----------Roles Distribution-------------------# 


plot_roles_distribution <- function(roles_df) {
  roles_summary <- roles_df %>% 
    group_by(Roles) %>% 
    count() %>% 
    ungroup() %>% 
    mutate(percent = round(n / sum(n) * 100, digits = 3))
  
  p <- roles_summary %>% 
    filter(!is.na(Roles)) %>% 
    mutate(Roles = capitalize(Roles)) %>% 
    ggplot(aes(x = reorder(Roles, percent), y = percent)) +
    geom_col(
      aes(fill = Roles),
      width = 0.7,
      show.legend = FALSE,
      color = "white",
      size = 0.3
    ) +
    scale_fill_manual(values = colors_10_new) +
    coord_flip() +
    theme_minimal() +
    theme(
      axis.title.y = element_blank(),
      axis.text.x = element_text(size = 15, color = "black"),
      axis.text.y = element_text(size = 15, color = "black", hjust = 1, margin = margin(r = 8)),
      axis.title.x = element_blank(),
      panel.grid.major.x = element_line(color = "grey90", size = 0.5),
      panel.grid.minor.x = element_blank(),
      panel.grid.major.y = element_blank(),
      panel.grid.minor.y = element_blank(),
      plot.margin = margin(20, 20, 20, 20)
    ) +
    scale_y_continuous(
      labels = function(x) paste0(x, "%"),
      expand = expansion(mult = c(0, 0.09)),
      breaks = pretty_breaks(n = 6)
    ) +
    geom_text(
      aes(label = paste0(round(percent, 1), "%")),
      hjust = -0.1,
      size = 4,
      color = "black"
    )
  
  return(p)
}

plot_roles_distribution(roles_df)

