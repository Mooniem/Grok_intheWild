## This file analyzes the frequency of Grok usage on X 
## input data requires collection of hourly frequency of posts from Grok and @grok
## Due to compliance with terms of service with X, the data required for this analysis cannot be released publicly. 

########## Data loading ####################
first_interactions_df <- read_csv(
  "../../data/interaction_counts_unique_first_collection_1202.csv.gz"
) %>%
  mutate(
    lang = ifelse(str_detect(category, "en"), "English", "all"),
    category = str_replace(category, "_en", ""),
    category = ifelse(category == "grok_all", "grok_tweets", category)
  ) %>% 
  mutate(
    time = floor_date(start_time, unit = "hour"),
    category_label = case_when(
      category == "grok_calls" ~ "Grok Prompt",
      category == "grok_replies" ~ "Grok reply posts",
      category == "grok_tweets" ~ "Grok Tweets",
      category == "replies_to_grok" ~ "Reply to Grok",
      category == "retweets_of_grok" ~ "Retweets of Grok"
    )
  ) %>%
  group_by(category, time, hour, lang, date, category_label) %>%
  filter(category %in% c("grok_calls", "grok_replies")) %>% 
  summarise(total_tweet_per_hour = sum(tweet_count)) 
 

### English language data for Grok call and Replies frequency 
english_df_distribution <- read_csv(
  "../../data/interaction_counts_unique_first_collection_1202.csv.gz"
) %>%
  mutate(
    lang = ifelse(str_detect(category, "en"), "English", "all"),
    category = str_replace(category, "_en", ""),
    category = ifelse(category == "grok_all", "grok_tweets", category)
  ) %>% 
  mutate(
    time = floor_date(start_time, unit = "hour"),
    category_label = case_when(
      category == "grok_calls" ~ "Grok Prompt",
      category == "grok_replies" ~ "Grok reply posts",
      category == "grok_tweets" ~ "Grok Tweets",
      category == "replies_to_grok" ~ "Reply to Grok",
      category == "retweets_of_grok" ~ "Retweets of Grok"
    )
  ) %>%
  group_by(lang, date, hour, category, time, category_label) %>% 
  slice_max(order_by = tweet_count, n = 1) %>%
  ungroup() %>% 
  group_by(category, time, hour, lang, date, category_label) %>%
  summarise(total_tweet_per_hour = sum(tweet_count)) %>% 
  filter(lang == "English")

### Other language usage data for Grok calls and replies #####
lang_df <- read_csv("../../data/lang_counts_1202.csv.gz")
processed_lang_df <- lang_df %>% 
  filter(category %in% c("calls", "replies")) %>% 
  filter(lang %in% c(
    "hindi", "german", "korean", "polish", "persian", "arabic",
    "french", "turkish", "japanese", "portuguese", "spanish"
  )) %>% 
  dplyr::select(date, hour, lang, tweet_count, category) %>% 
  unique() %>% 
  group_by(lang, date, hour, category) %>% 
  slice_max(order_by = tweet_count, n = 1) %>%
  ungroup()


########## Preprocessing ####################

# Calculate all_count (all languages combined)
all_count <- first_interactions_df %>% 
  filter(lang == "all") %>% 
  filter(category %in% c("grok_calls", "grok_replies")) %>% 
  dplyr::select(date, total_tweet_per_hour, category, hour) %>% 
  pivot_wider(values_from = total_tweet_per_hour, names_from = category) %>% 
  ungroup() %>% 
  dplyr::select(-time, -lang) %>% 
  rename(
    "grok_calls_all" = "grok_calls",
    "grok_replies_all" = "grok_replies"
  )

# Calculate english_count
english_count <- first_interactions_df %>%
  filter(lang == "English") %>% 
  filter(category %in% c("grok_calls", "grok_replies")) %>% 
  dplyr::select(date, total_tweet_per_hour, category, hour) %>% 
  pivot_wider(values_from = total_tweet_per_hour, names_from = category) %>% 
  ungroup() %>% 
  dplyr::select(-time)



# Process other languages
other_lang_df <- processed_lang_df %>% 
  unique() %>% 
  filter(!lang == "chinese") %>% 
  group_by(date, category, lang, hour) %>% 
  summarise(total = sum(tweet_count), .groups = "drop") %>% 
  pivot_wider(values_from = total, names_from = category) %>% 
  rename("grok_replies" = "replies", "grok_calls" = "calls")

# Combine English and other languages
full_lang_df <- rbind(english_count, other_lang_df)

# Calculate percentages
processed_count_full_stat <- full_lang_df %>% 
  left_join(all_count, by = c("date", "hour")) %>% 
  mutate(
    grok_calls_percent = round(grok_calls / grok_calls_all, digits = 3),
    grok_replies_percent = round(grok_replies / grok_replies_all, digits = 3)
  ) %>% 
  dplyr::select(lang, grok_calls_percent, grok_replies_percent, date, hour) %>% 
  pivot_longer(
    cols = c(grok_calls_percent, grok_replies_percent),
    names_to = "category"
  ) %>% 
  mutate(category = ifelse(category == "grok_calls_percent", "Grok Prompt", "Grok reply posts"))

# Summarize statistics for all languages 
processed_count_full_stat_summary <- processed_count_full_stat %>% 
  filter(!is.na(value)) %>%
  filter(!value == "NaN") %>% 
  filter(!value == Inf) %>% 
  group_by(lang, category) %>%
  mutate(lang = capitalize(lang)) %>% 
  summarise(
    mean = mean(value) * 100,
    se = 100 * sd(value) / sqrt(n()),
    .groups = "drop"
  )


  
########## Figure 1: Number of English Grok Calls and Replies Per day  ######
plot_grok_usage_over_time <- function(df, lang = "English", title = "Number of English Posts per Day") {
  count_df_per_day <- df %>% 
    filter(lang == !!lang) %>% 
    filter(category_label %in% c("Grok Prompt", "Grok reply posts")) %>%
    mutate(day = floor_date(time, unit = "day")) %>%
    group_by(day, category_label) %>%
    summarise(total_tweets_per_day = sum(total_tweet_per_hour, na.rm = TRUE), .groups = "drop")
  
  p <- ggplot(
    data = count_df_per_day,
    aes(x = day, y = total_tweets_per_day, color = category_label)
  ) +
    geom_line(size = 1, alpha = 0.8) +
    scale_color_manual(values = c("#0173B2", "#DE8F05"), name = "Category") +
    scale_x_datetime(date_breaks = "1 week", date_labels = "%m/%d") +
    scale_y_continuous(
      labels = scales::comma_format(),
      expand = expansion(mult = c(0, 0.05))
    ) +
    theme_minimal(base_size = 12) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major.x = element_blank(),
      panel.grid.major.y = element_blank(),
      axis.ticks.x = element_line(color = "black", linewidth = 0.5),
      panel.border = element_rect(color = "black", fill = NA, size = 0.5),
      axis.text.x = element_text(angle = 45, hjust = 1, size = 13, color = "black"),
      axis.text.y = element_text(size = 15, color = "black"),
      axis.title.x = element_blank(),
      axis.title.y = element_text(size = 15, margin = margin(r = 10)),
      legend.position = "bottom",
      legend.title = element_text(size = 15, face = "bold"),
      legend.text = element_text(size = 15),
      legend.key.width = unit(1.5, "cm"),
      legend.margin = margin(t = 15),
      plot.margin = margin(t = 20, r = 20, b = 15, l = 20),
      plot.background = element_rect(fill = "white", color = NA),
      panel.background = element_rect(fill = "white", color = NA)
    ) +
    labs(y = title, color = "Post Category")
  
  return(p)
}

plot_grok_usage_over_time(first_interactions_df)


########### Bootstrapped Frequency ################
# Calculate ratio counting all languages 
ratio_grok_replies_grok_calls <- first_interactions_df %>% 
  filter(lang == "all") %>% 
  filter(category %in% c("grok_calls", "grok_replies")) %>% 
  dplyr::select(time, category, total_tweet_per_hour) %>% 
  pivot_wider(values_from = total_tweet_per_hour, names_from = category) %>% 
  mutate(ratio = grok_replies / grok_calls) %>% 
  filter(grok_replies> 0) # remove data point where we don't observe any grok replies 

cat("\n\nRatio Summary (Grok Replies / Grok Calls):\n")
print(summary(ratio_grok_replies_grok_calls$ratio))

# Bootstrap
set.seed(123)
mean_func <- function(data, indices) {
  mean(data[indices])
}

boot_res <- boot(ratio_grok_replies_grok_calls$ratio, statistic = mean_func, R = 5000)
cat("\n\nBootstrapped 95% CI:\n")
print(boot.ci(boot_res, type = "perc"))


# Ratio of Grok Reply (English)
# Overall stat for Grok Prompt and Grok Reply in English 
first_interactions_df %>% 
  filter(lang=="English") %>% 
  group_by(category) %>% 
  summarise(median_tweet_per_hour=median(total_tweet_per_hour),
            average_tweet_per_hour=round(mean(total_tweet_per_hour),digits=0),
            min(total_tweet_per_hour),
            max(total_tweet_per_hour)) %>% 
  kbl() %>% 
  kable_styling()

# Calculate Ratio of Grok Reply / Grok Prompt 
ratio_grok_replies_grok_calls <- first_interactions_df %>% 
  filter(lang=="English") %>% 
  filter(category%in%c("grok_calls","grok_replies")) %>% 
  dplyr::select(time,category,total_tweet_per_hour) %>% 
  pivot_wider(values_from = total_tweet_per_hour,names_from = category) %>% 
  mutate(ratio = grok_replies/grok_calls) %>% filter(grok_replies>0)

summary(ratio_grok_replies_grok_calls$ratio)
set.seed(123)
boot_res <- boot(ratio_grok_replies_grok_calls$ratio, statistic = mean_func, R = 5000)

# 95% CI
boot.ci(boot_res, type="perc")




###########Figure 9:  Distribution of language posts with Grok ##########
plot_language_distribution <- function(df) {
  p <- df %>% 
    ggplot(aes(x = mean, y = reorder(lang, mean))) +
    geom_col(fill = "#0173B2", width = 0.9) +
    geom_errorbar(
      aes(xmin = mean - se, xmax = mean + se),
      width = 0.5, linewidth = 0.3, color = "black"
    ) +
    theme_minimal(base_size = 11) +
    facet_wrap2(~category) +
    labs(y = "Language") +
    scale_x_continuous(
      labels = percent_format(scale = 1),
      expand = expansion(mult = c(0, 0.05)),
      breaks = pretty_breaks(n = 5)
    ) +
    theme(  
      axis.title.x = element_blank(),
      panel.spacing = unit(2, "lines"),
      axis.text.x = element_text(size = 13),
      axis.title.y = element_text(size = 14),
      axis.text.y = element_text(size = 13),
      strip.text = element_text(size = 15)
    )
  
  return(p)
}
plot_language_distribution(processed_count_full_stat_summary)