# Engagement

#---------- Load data------------# 
x_df<- read_csv("../../new_data/english_chained_conversation.csv.gz")
engagement_df <-read_csv("../../new_data/24_48_engagement_data.csv.gz")
reply_tweet<- x_df %>% filter(Chain_category=="grok_reply") %>% dplyr::select(tweet_id)
grok_reply_engagement_post_48 <-engagement_df %>% filter(tweet_id %in% reply_tweet$tweet_id) %>% 
  filter(collection_time=="48hr") %>% dplyr::select(tweet_id,retweet_count,like_count,reply_count,quote_count,bookmark_count,view_count) %>%   group_by(tweet_id) %>%
  slice_max(retweet_count, n = 1, with_ties = FALSE) %>%
  ungroup()

# Engagment with Root Tweet at collection time 
x_df %>% 
  dplyr::select(tweet_id,Chain_category,retweet_count,like_count,reply_count,quote_count,bookmark_count,view_count) %>% 
  filter(Chain_category=="root_tweet") %>% 
  filter(!is.na(like_count)) %>%  # filter users that dont have information
  pivot_longer(cols=c(retweet_count,like_count,reply_count,quote_count,bookmark_count,view_count),values_to = "Count",names_to = "Type") %>% 
  group_by(Type) %>% 
  summarise(average = mean(Count),
            median = median(Count),
            sd = round(sd(Count),2),
            min = min(Count),
            max = max(Count)) %>% kbl() %>% kable_styling()

root_post_df <- x_df %>% 
  dplyr::select(tweet_id,Chain_category,retweet_count,like_count,reply_count,quote_count,bookmark_count,view_count) %>% 
  filter(Chain_category=="root_tweet") %>% filter(!is.na(like_count)) 


# percent of root posts that have 0 view, likes, reply, retweets at 0 hr 
root_post_df %>% 
  dplyr::select(tweet_id,view_count,like_count,retweet_count,reply_count) %>% 
  pivot_longer(names_to = "type", values_to = "count",
               cols = c(view_count,like_count,retweet_count,reply_count)) %>% 
  group_by(type,count) %>% 
  count() %>%ungroup() %>% 
  group_by(type) %>% 
  mutate(percent = n/sum(n)) %>% 
  filter(count==0) %>% kbl() %>% kable_styling()

st(root_post_df %>% dplyr::select(-tweet_id,-Chain_category),add.median = TRUE)


##Engagement with Grok Reply
print(paste("Total number of grok reply tweets that have engagement stats after 48 hr: ",nrow(grok_reply_engagement_post_48)))
# post 48 hr engagement check 
st(grok_reply_engagement_post_48%>% dplyr::select(view_count,like_count,retweet_count,reply_count,quote_count),add.median = TRUE,title = "Post 48-hour Engagment Stat for Grok Reply Posts")


test_df1<-grok_reply_engagement_post_48 %>% 
  group_by(tweet_id) %>% slice_max(view_count, n = 1, with_ties = FALSE) %>%
  ungroup() %>% 
  dplyr::select(c(tweet_id, retweet_count,like_count,reply_count,view_count)) %>% 
  pivot_longer(cols=c(retweet_count,like_count,reply_count,view_count),values_to = "Count",names_to = "Type") %>% mutate(Chain_category="Grok Reply") 

test_df2<-x_df %>% 
  dplyr::select(tweet_id,Chain_category,retweet_count,like_count,reply_count,view_count) %>% 
  filter(Chain_category=="root_tweet") %>% 
  pivot_longer(cols=c(retweet_count,like_count,reply_count,view_count),values_to = "Count",names_to = "Type") %>% mutate(Chain_category="Root Post")

test_df <- rbind(test_df1,test_df2)
## ECDF 

##Figure 3
test_df %>%
  mutate(log_Count = log10(Count+1),
         Type = str_replace(Type,"_count","")) %>% 
  mutate(Type=capitalize(Type)) %>% 
  ggplot(aes(x = log_Count,color=Type)) +
  stat_ecdf(geom = "step",show.legend = FALSE,size=1.2) +
  scale_color_manual(values=colors_5_evi)+
  xlab(expression(Log[10]~"(Count)"))+
  theme_minimal()+
  # scale_x_continuous(breaks = seq(0, 20, by = 5), labels = scales::label_number(),
  #                    limits=c(0,20))+
  theme(
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_line(color = "grey90", size = 0.3),
    panel.grid.major.y = element_line(color = "grey90", size = 0.3),
    panel.border = element_rect(color = "black", fill = NA, size = 0.5),
    axis.text.x = element_text(size = 12, color = "black"),
    axis.text.y = element_text(size = 12, color = "black"),
    axis.title.x = element_text(size = 14, margin = margin(t = 10)),
    axis.title.y = element_text(size = 14, margin = margin(r = 10)),
    strip.text = element_text(size=14,margin = margin(r = 10),face = "bold"),
    legend.position = "bottom",
    legend.text = element_text(size = 12),
    legend.key.width = unit(1.5, "cm"),
    legend.margin = margin(t = 15),
    plot.margin = margin(t = 20, r = 20, b = 15, l = 20),
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA)
  ) +
  facet_grid2(Type~Chain_category, scales = "free_x")+
  labs(y="ECDF")
ggsave("./figure/Engagement_root_tweet.pdf",height = 6,width = 8)
rm(test_df1)
rm(test_df2)
rm(test_df)



### KS-TEST on engagement data post 48 hr for grok reply 

results_list <- list()
vars <- unique(test_df$Type)
for (v in vars) {
  grok_reply_count <- test_df1 %>%filter(Type==v)
  root_count <- test_df2 %>% filter(Type==v)
  ks <- ks.test(
    grok_reply_count$Count,
    root_count$Count
  )
  print(ks)
  
  results_list[[v]] <- data.frame(
    variable    = v,
    D_statistic_48hr = unname(ks$statistic)
  )
}
results_df <- do.call(rbind, results_list)
results_df %>% kbl()
# results_df %>%  kable(format="latex")

### Percentage of 0 engagement 

grok_reply_engagement_post_48 %>% ungroup() %>% filter(view_count==0) %>% count()

grok_reply_engagement_post_48 %>% dplyr::select(tweet_id,view_count,like_count,retweet_count,reply_count) %>%
  pivot_longer(names_to = "type", values_to = "count",cols = c(view_count,like_count,retweet_count,reply_count)) %>% 
  group_by(type,count) %>% count() %>%ungroup() %>% 
  group_by(type) %>% 
  mutate(percent = round(n/sum(n)*100,digits = 3)) %>% 
  filter(count==0) %>% 
  kbl() %>% 
  kable_styling()



### Grok Reply Posts that have most engagement -- Top 10  ( can only run with full data - not anonymized data)
x_df %>% dplyr::select(Chain_category,tweet_id,full_text) %>% 
  filter(Chain_category=="grok_reply") %>% 
  unique() %>% 
  left_join(grok_reply_engagement_post_48,by="tweet_id") %>% 
  arrange(-view_count) %>% head(5) %>% kbl() %>% kable_styling()
