# 00_setup.R
# Load all required libraries and define constants

# Load libraries
library(tidyverse)
library(Hmisc)
library(kableExtra)
library(mapview)
library(tidytext)
library(sf)
library(rnaturalearth)
library(ggh4x)
library(lubridate)
library(ggstatsplot)
library(ggplot2)
library(scales)
library(stargazer)
library(vtable)
library(readr)
library(boot)
library(UpSetR)
library(ggsci)
library(janitor)

colors_5_evi <- c("#bb3e03","#ee9b00",'#43aa8b',"#005f73","#264653")
colors_6_evi <- c("#bb3e03","#ee9b00",'#43aa8b',"#005f73","#264653",'#815ac0')
colors_song <- c("#91321c","#d97c62","#F9d367",'#ca6702',"#367349","#c49162","#c8a65f","#346c9d","#3c839f","#d4a696","#264653")
colors_2_evi <- c("#bb3e03",'#43aa8b')
colors_5 <- c("#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51")
colors <- c("#bb3e03","#ec8c74","#f4a261","#ee9b00","#005f73","#264653")
colors_4 <-c("#fed9b7","#00afb9","#fdfcdc","#f07167")
colors_4_light <- c("#afcbcf","#f6bd4e","#E96c66")
colors_3 <-c("#00afb9","#f9c74f","#f07167")
colors_2 <- c("#BB3E03" ,"#457b9d")
colors_2_light <- c("#ea801c","#1a80bb")
colors_2_light2<-c("#efb21e","#003831")
colors_10 <- c('#f94144','#ca6702','#f8961e','#f9844a','#f9c74f','#90be6d','#43aa8b','#4d908e','#577590','#4091c9' ,'#277da1', '#815ac0')

colors_10_new<- c("#001219", "#005f73", "#0a9396", "#94d2bd", "#e9d8a6", "#ee9b00", "#ca6702", "#bb3e03", "#ae2012", "#9b2226")
# Define constants
CURRENT_DATE <- as.Date("2025-12-08")
START_DATE <- as.Date("2025-09-02")
END_DATE <- as.Date("2025-09-09")

# Cluster order for visualizations
CLUSTER_ORDER <- c(
  "American Patriotism",
  "Football Fan Culture",
  "Indian Nationalism",
  "Christian faith and beliefs",
  "Web3 Marketing Roles",
  "Trading and Investing",
  "AI Innovation and Ethics",
  "Social Media Engagement",
  "Anger and Frustration"
)

CLUSTER_ORDER_15 <- c(
  CLUSTER_ORDER,
  "Social Media Accounts",
  "Education and Careers",
  "AI Startup Ecosystem",
  "Twitter Engagement Dynamics",
  "Music Industry Professionals",
  "Faith and Islam"
)

# Initialize results table
metrics <- tibble()

# Helper functions for metrics tracking
push_metric <- function(name, value) {
  tibble(
    metric = name,
    value = value,
    chunk = knitr::opts_current$get("label"),
    time = Sys.time()
  )
}

push_results <- function(df, tag) {
  df %>%
    mutate(
      tag = tag,
      timestamp = Sys.time()
    )
}

# Create output directory if it doesn't exist
if (!dir.exists("figure")) dir.create("figure")
if (!dir.exists("output")) dir.create("output")