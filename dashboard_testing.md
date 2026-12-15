# Streamlit Dashboard Testing Checklist

**Course:** COE203  
**Project:** Project 4 – Campus Café Orders Data Analysis  
**Team member:** Ibrahim Aljifri  
**Student ID:** 2509115325  
**GitHub:** [@ibrajif](https://github.com/ibrajif)

## Testing Purpose

This checklist is used to review the Streamlit dashboard in `app.py`. Complete each test on the running application and record the actual result. Do not mark a test as passed unless it has been checked.

## Test Environment

- Python version: ____________________
- Streamlit version: ____________________
- Test date: ____________________
- Dataset/database version: ____________________

## Dashboard Tests

| # | Test | Expected behavior | Actual result |
|---|---|---|---|
| 1 | Launch dashboard with `streamlit run app.py` | Dashboard opens without an application error. | Not tested |
| 2 | Load data from `orders.db` | Dashboard displays records from the SQLite `orders` table. | Not tested |
| 3 | Check total orders metric | Metric matches the number of records in the selected data. | Not tested |
| 4 | Check total sales metric | Metric matches the sum of `price_tl` for the selected data. | Not tested |
| 5 | Check average waiting time | Metric matches the mean of available `wait_min` values. | Not tested |
| 6 | Check refunds metric | Metric matches the sum of `refunds` for the selected data. | Not tested |
| 7 | Filter by branch | Selecting a branch updates the displayed data and metrics. | Not tested |
| 8 | Filter by channel | Selecting a channel updates the displayed data and metrics. | Not tested |
| 9 | Combine branch and channel filters | Both filters are applied together. | Not tested |
| 10 | Review charts and data table | Charts and table reflect the filtered dataset. | Not tested |

## Issues Found

Record any unexpected behavior, error messages, or visual problems here:

- No results recorded yet.

## Test Summary

- Tests completed: ______ / 10
- Tests passed: ______
- Tests failed: ______
- Notes / follow-up fixes: ______________________________

## Contribution

This document records the dashboard quality-assurance work. The tester should complete the checklist based on actual testing before committing the file to the project repository.
