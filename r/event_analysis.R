# Starter event-window analysis. Monthly/daily observations must match their true frequency.
suppressPackageStartupMessages({
  library(tidyverse)
  library(lubridate)
  library(fixest)
})

root <- normalizePath(file.path(getwd()), mustWork = FALSE)
trends_path <- file.path(root, "data", "templates", "search_interest.csv")
events_path <- file.path(root, "data", "templates", "appointments.csv")
trends <- read_csv(trends_path, show_col_types = FALSE)
events <- read_csv(events_path, show_col_types = FALSE)

if (nrow(trends) == 0 || nrow(events) == 0) {
  message("Add Google Trends observations before running event-window analysis.")
} else {
  trends <- trends %>% mutate(date = as.Date(date))
  events <- events %>% mutate(announcement_date = as.Date(announcement_date))
  event_data <- trends %>%
    inner_join(events %>% filter(event_type == "appointment") %>% select(event_id, brand, announcement_date),
               by = "brand") %>%
    mutate(relative_day = as.integer(date - announcement_date),
           event_window = case_when(
             between(relative_day, -30, -1) ~ "pre_30",
             between(relative_day, 0, 7) ~ "days_0_7",
             between(relative_day, 8, 30) ~ "days_8_30",
             between(relative_day, 31, 90) ~ "days_31_90",
             TRUE ~ NA_character_
           )) %>%
    filter(!is.na(event_window))

  event_summary <- event_data %>%
    group_by(event_id, brand, event_window) %>%
    summarise(mean_interest = mean(trends_index, na.rm = TRUE), n = n(), .groups = "drop")
  write_csv(event_summary, "reports/event_window_attention.csv")
  print(event_summary)
}
