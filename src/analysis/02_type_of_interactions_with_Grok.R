#This file analyzes the location within a conversation where user prompts Grok 

#### Load data 

x_df<- read_csv("../../new_data/english_chained_conversation.csv.gz")
# Table 1: Types of interactions 

#####Root->Grok Call->Grok Reply
interaction_df1 <- x_df %>% 
  filter(Chain_category=="grok_call") %>% 
  mutate(is_root_grok_call = ifelse(tweet_id==conversation_id,1,0),
         is_grok_call_reply_to_root = ifelse(in_reply_to_status_id==conversation_id,1,0)) %>% 
  mutate(Type_of_Interactions = 
           case_when(is_root_grok_call==1 ~"Root==Grok Call",
                     (is_root_grok_call==0) &(is_grok_call_reply_to_root==1)~"Root->Grok Call->Grok Reply",
                     TRUE~"None")) %>% filter(!Type_of_Interactions=="None") %>% 
  dplyr::select(triplet_id,Type_of_Interactions)
#####Root->Focal->Grok Call->Grok Reply
interaction_df2<- x_df %>%
  filter(Chain_category=="focal_tweet") %>% 
  mutate(Type_of_Interactions = ifelse(in_reply_to_status_id==conversation_id,"Root->Focal->Grok Call->Grok Reply","Other")) %>%
  filter(Type_of_Interactions=="Root->Focal->Grok Call->Grok Reply") %>% 
  dplyr::select(triplet_id,Type_of_Interactions)
#####Root->...->Grok Call-> Grok Reply
interaction_df3<- x_df %>%
  filter(Chain_category=="focal_tweet") %>% 
  mutate(Type_of_Interactions = ifelse(!in_reply_to_status_id==conversation_id, "Root->...->Grok Call-> Grok Reply","Other")) %>%
  filter(Type_of_Interactions=="Root->...->Grok Call-> Grok Reply") %>% 
  dplyr::select(triplet_id,Type_of_Interactions)

interaction_df<- rbind(interaction_df1,interaction_df2,interaction_df3)


##### Table 1
x_df %>%
  filter(Chain_category=="grok_call") %>% 
  dplyr::select(triplet_id) %>% 
  left_join(interaction_df,by="triplet_id") %>% 
  group_by(Type_of_Interactions) %>% 
  filter(!is.na(Type_of_Interactions)) %>% 
  count() %>%
  mutate(Type_of_Interactions =factor(Type_of_Interactions,
                                      levels=c("Root==Grok Call",
                                               "Root->Grok Call->Grok Reply",
                                               "Root->Focal->Grok Call->Grok Reply",
                                               "Root->...->Grok Call-> Grok Reply"))) %>% 
  ungroup() %>% 
  mutate(percent=round(n/sum(n),digits = 3)*100 )%>%
  arrange(-percent) %>% 
  kbl() %>% kable_styling(c("striped", "hover", "condensed", "responsive"))


missing_n <- x_df %>%
  filter(Chain_category=="grok_call") %>% 
  dplyr::select(triplet_id) %>% 
  left_join(interaction_df,by="triplet_id") %>% 
  filter(is.na(Type_of_Interactions))
print(paste0("Chains of convo that cant be classified: ", nrow(missing_n)))

