# SignupGenius to Smartsheet Sync Tool

A scheduled AWS Lambda automation tool that synchronizes volunteer registration data between SignupGenius and Smartsheet using REST APIs and CloudWatch Events.

## Features

- **Scheduled Sync**: Runs automatically daily via AWS CloudWatch Events with cron expressions
- **Smart Comparison**: Only updates records that have actually changed
- **Date Filtering**: Focuses on future volunteer shifts, ignoring past events
- **Status Tracking**: Maintains registration status (New, Updated, Deleted)
- **Error Handling**: Robust API error handling and logging

## Architecture

- **AWS Lambda**: Serverless execution environment
- **AWS CloudWatch Events**: Scheduled trigger using cron expressions
- **SignupGenius API**: Source of volunteer registration data
- **Smartsheet API**: Target destination for organized data storage
- **Python 3.9**: Runtime environment