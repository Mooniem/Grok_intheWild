
#---------- Load data------------#  
full_user_df <- read_csv(
  "../../new_data/user_data.csv.gz",
  col_types = cols(user_id = col_character())
)
x_df<- read_csv("../../new_data/english_chained_conversation.csv.gz")
distinct_user_df <- full_user_df %>%
  group_by(user_id) %>%
  slice(n()) 

user_df <- x_df %>% 
  filter(Chain_category == "grok_call") %>%
  distinct(user_id) %>%
  left_join(distinct_user_df, by = "user_id") %>% 
  filter(!is.na(user_following_count))

user_df %>% filter(!is.na(user_profile_description))

user_df %>% dplyr::select(user_id) %>% unique()
# ----

#---------- Load data------------#  
# User Content

## Unique user count
print(paste("Total number of unique user info: ",nrow(user_df)))
print(paste("Success collection of information for this number of Grok call user:",nrow(user_df %>% filter(!is.na(username) ))))
print(paste("Unique user profile count with non-empty description: "))
user_df %>% filter(!is.na(user_profile_description)&!is.na(username)) %>% nrow() # cannot run with anonymized user data
user_df$user_id<-as.character(user_df$user_id)# cannot run with anonymized user data

#Table 2 summary stats for all user

st(user_df %>% filter(!is.na(user_followers_count)), 
   vars =c("user_followers_count","user_following_count","user_like_count","user_tweet_count","user_account_age"),add.median = TRUE)

user_df %>% 
  dplyr::select(c("user_id","user_followers_count","user_following_count","user_like_count","user_tweet_count","user_account_age")) %>% 
  pivot_longer(cols=c("user_followers_count","user_following_count","user_like_count","user_tweet_count","user_account_age"),names_to = "var",values_to = "value") %>% 
  group_by(var) %>% 
  filter(!is.na(value)) %>% 
  summarise(median(value),mean(value))




## Verification
user_df %>% 
  filter(!is.na(username)) %>% 
  group_by(user_verified) %>% count() %>% 
  ungroup() %>% 
  mutate(percent= round(n/sum(n),digit=3)*100)

## Who calls grok often in our samples? 
high_frequency_caller <- x_df %>% filter(Chain_category=="grok_call") %>% 
  group_by(user_id) %>% 
  count() %>% arrange(-n) %>%
  filter(n>3) %>% unique()

min(high_frequency_caller$n)
max(high_frequency_caller$n)


# --- Cannot run with anonymized data
high_frequency_caller %>% left_join(distinct_user_df,by=c("user_id")) %>% 
  dplyr::select(username,
                user_followers_count,
                user_following_count,
                user_tweet_count,
                user_profile_description,
                user_tweet_count) %>% 
  kbl() %>%   
  kable_styling(bootstrap_options = c("striped", "hover", "condensed", "responsive"))

#
high_frequency_caller %>% left_join(distinct_user_df,by=c("user_id")) %>% filter(!is.na(username)) %>% nrow()

# number of users that have more than 1000 followers and postsed more than three times in our dataset
high_frequency_caller %>% left_join(distinct_user_df,by=c("user_id")) %>% filter(user_followers_count>1000) %>% nrow()

# Summary Stats of High Frequent Grok Call Users (shows up more than 3 times in our dataset)

this_df <- user_df %>% filter(user_id %in% high_frequency_caller$user_id)
distinct_user_df$user_followers_count <- as.numeric(distinct_user_df$user_followers_count)
distinct_user_df$user_like_count <- as.numeric(distinct_user_df$user_like_count)
distinct_user_df$user_tweet_count <- as.numeric(distinct_user_df$user_tweet_count)
st(this_df, vars = c("user_followers_count","user_following_count","user_like_count","user_tweet_count","user_listed_count","user_account_age"),add.median = TRUE)




# User Profile Clustering 


user_model_cluster <- read_csv("../../new_data/user_model_topics.csv.gz")%>% 
  rename("user_id"="doc_id","user_cluster"="Top_n_words") 
x_df<- read_csv("../../new_data/english_chained_conversation.csv.gz")

# top cluster

top_20<-user_model_cluster %>% 
  filter(!Topic=="-1") %>% 
  group_by(user_cluster) %>% 
  count() %>% 
  arrange(-n) %>% 
  head(20)
  

top_10<-user_model_cluster %>% 
  filter(!Topic=="-1") %>% 
  group_by(user_cluster) %>% 
  count() %>% 
  arrange(-n) %>% 
  head(10)

cluster_order<-top_20$user_cluster  
  
  
  
taxonomy_binary$grok_call_id <- as.character(taxonomy_binary$grok_call_id)
grok_call_df <- x_df %>% 
  filter(Chain_category=="grok_call") %>% 
  dplyr::select(triplet_id,tweet_id,user_id)
# grok_call_df$user_id<- as.character(grok_call_df$user_id)

# merging task classification, roles classification, and user cluster together
merged_user_task_taxonomy_df <- grok_call_df %>% 
  left_join(taxonomy_classification_df %>%dplyr::select(triplet_id,gemini_pro_category_1),by="triplet_id") %>% 
  left_join(user_model_cluster,by="user_id") %>% 
  left_join(roles_df,by="triplet_id")

#
cross_user_cluster_roles <- merged_user_task_taxonomy_df %>%
  filter(!Topic=="-1") %>% 
  filter(!is.na(Roles)) %>% 
  group_by(user_cluster,Roles) %>% 
  count() %>% 
  ungroup() %>% 
  group_by(user_cluster) %>% 
  mutate(percent=n/sum(n)*100,total_n = sum(n))  



cross_user_cluster_roles$user_cluster<-factor(cross_user_cluster_roles$user_cluster,levels=cluster_order)

# Count of frequency of user cluster
user_model_cluster_size <- user_model_cluster %>% group_by(user_cluster) %>% count() %>% arrange(-n)
kable(user_model_cluster_size,format="latex",)


# Visualization 

test_df <-merged_user_task_taxonomy_df %>%
  filter(!Topic=="-1") %>% 
  filter(!is.na(Roles)) %>% 
  group_by(user_cluster,Roles) %>% 
  count() %>% 
  ungroup() %>% 
  group_by(Roles) %>% 
  mutate(percent=n/sum(n)*100,total_n = sum(n))  

# Figure 8 
colors_4_role<- c(  "#0a9396", "#001219","#9b2226","#94d2bd")

cross_user_cluster_roles%>% 
  filter(Roles %in% c("advocate","adversary","truth arbiter","creative partner")) %>% 
  mutate(
    Roles = factor(
      Roles,
      levels = c("advocate","adversary","truth arbiter","creative partner"),
      labels = c("Advocate","Adversary","Truth Arbiter","Creative Partner")
    )
  ) %>% 
  filter(user_cluster %in%cluster_order) %>%
  # filter(str_detect(user_cluster,"AI")) %>% 
  mutate(dummy = ifelse(Roles=="advocate",percent,-100)) %>% 
  ggplot(aes(x=reorder(user_cluster,dummy), y=percent,fill=Roles))+
  geom_col(show.legend = FALSE)+
  geom_text(
    aes(label = paste0(round(percent, 1), "%")),
    hjust = -0.05,
    size = 7,
    color = "black")+
  scale_fill_manual(values=colors_4_role)+
  coord_flip()+
  facet_wrap2(
    ~Roles
  )+
  scale_y_continuous(expand = expansion(mult = c(0, 0.5)))+
  theme_minimal() +
  theme(
    axis.title.y = element_blank(),
    axis.text.x = element_text(size = 23, color = "black",lineheight = 1.5),
    axis.text.y = element_text(size = 23, color = "black",lineheight = 1.2),
    axis.title.x = element_blank(),
    strip.text = element_text(size = 21, face = "bold",margin=margin(l=0.1,r=0.1,b=1,t=1)),
    strip.background = element_rect(fill = "grey95", color = "white"),
    panel.grid.major.x = element_line(color = "grey90", size = 0.5),
    panel.grid.minor.x = element_blank(),
    panel.grid.major.y = element_blank(),
    panel.grid.minor.y = element_blank(),
    panel.spacing = unit(10, "mm"),
    plot.margin = margin(10, 10, 10, 10)
  ) 
ggsave("./figure/cross_user_cluster_roles_reverse_top20.pdf",height = 13,width = 12)


# Figure 14
colors_6<- c(  "#e9d8a6", "#ee9b00",  "#ae2012","#ca6702", "#bb3e03","#005f73")
ordering <- cross_user_cluster_roles %>%
  filter(Roles == "oracle", user_cluster %in% cluster_order) %>%
  arrange(-percent) %>%
  pull(user_cluster)

cross_user_cluster_roles%>% 
  filter(!Roles %in% c("advocate","adversary","truth arbiter","creative partner")) %>% 
  mutate(Roles = factor(Roles, 
                        levels=c("oracle","platform guardian","stooge","platform insider","research subject","advisor"),
                        labels=c("Oracle","Platform Guardian","Stooge","Platform Insider","Research Subject","Advisor")),
         user_cluster=factor(user_cluster,rev(ordering))) %>% 
  filter(user_cluster %in%cluster_order) %>% 
  mutate(dummy = ifelse(Roles=="oracle",percent,-100)) %>% 
  ggplot(aes(x=user_cluster, y=percent,fill=Roles))+
  geom_col(show.legend = FALSE)+
  geom_text(
    aes(label = paste0(round(percent, 1), "%")),
    hjust = -0.05,
    size = 4,
    color = "black")+
  scale_fill_manual(values=colors_6)+
  coord_flip()+
  facet_wrap2(
    ~Roles,ncol=3
  )+
  scale_y_continuous(expand = expansion(mult = c(0, 0.25)))+
  theme_minimal() +
  theme(
    axis.title.y = element_blank(),
    axis.text.x = element_text(size = 14, color = "black"),
    axis.text.y = element_text(size = 12, color = "black"),
    axis.title.x = element_blank(),
    strip.text = element_text(size = 15, face = "bold",margin=margin(l=0.1,r=0.1,b=1,t=1)),
    strip.background = element_rect(fill = "grey95", color = "white"),
    panel.grid.major.x = element_line(color = "grey90", size = 0.5),
    panel.grid.minor.x = element_blank(),
    panel.grid.major.y = element_blank(),
    panel.grid.minor.y = element_blank(),
    panel.spacing = unit(1, "lines"),
    plot.margin = margin(10, 10,10, 10)
  ) 
ggsave("./figure/cross_user_cluster_roles_reverse_2_top20.pdf",width = 14,height = 8)


cross_user_cluster_roles%>% 
  mutate(Roles = str_to_title(Roles)) %>% 
  filter(user_cluster %in% cluster_order) %>% 
  mutate(dummy = ifelse(Roles=="Oracle",percent,-100)) %>% 
  ggplot(aes(x=reorder(Roles,dummy), y=percent,fill=Roles))+
  geom_col(show.legend = FALSE)+
  geom_text(
    aes(label = paste0(round(percent, 1), "%")),
    hjust = -0.05,
    size = 4,
    color = "black")+
  scale_fill_manual(values=colors_10_new)+
  coord_flip()+
  facet_wrap2(
    ~user_cluster,
    labeller = labeller(user_cluster = label_wrap_gen(width = 20))
  )+
  scale_y_continuous(expand = expansion(mult = c(0, 0.25)))+
  theme_minimal() +
  theme(
    axis.title.y = element_blank(),
    axis.text.x = element_text(size = 14, color = "black"),
    axis.text.y = element_text(size = 12, color = "black"),
    axis.title.x = element_blank(),
    strip.text = element_text(size = 13, face = "bold",margin=margin(l=0.1,r=0.1,b=1,t=1)),
    strip.background = element_rect(fill = "grey95", color = "white"),
    panel.grid.major.x = element_line(color = "grey90", size = 0.5),
    panel.grid.minor.x = element_blank(),
    panel.grid.major.y = element_blank(),
    panel.grid.minor.y = element_blank(),
    panel.spacing = unit(1, "lines"),
    plot.margin = margin(10, 10,10, 10)
  ) 
ggsave("./figure/cross_user_cluster_roles_full.pdf",width = 15,height = 10)



