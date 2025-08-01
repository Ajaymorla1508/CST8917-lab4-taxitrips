# Real-Time Trip Event Analysis Lab

## Overview

This lab demonstrates building a real-time event-driven system to analyze taxi trip data using Azure services. The system ingests trip events from **Azure Event Hub**, processes them with an **Azure Function**, orchestrates the workflow with an **Azure Logic App**, and sends notifications via **Microsoft Teams Adaptive Cards**.

---

## Architecture

Event Hub → Azure Function (Analyze Trips) → Logic App → Microsoft Teams Adaptive Cards

yaml
Copy code

---

## Prerequisites

- Azure subscription
- Azure CLI installed and logged in (`az login`)
- Visual Studio Code with Azure Functions and Python extensions
- Microsoft Teams channel with Incoming Webhook configured

---

## Step 1: Create Azure Resources

### 1.1 Create Resource Group

- Name: `trip-monitoring-rg`
- Location: Same region for all resources (e.g., East US)

### 1.2 Create Event Hub Namespace and Event Hub

- Namespace: `trip-namespace`
- Event Hub: `taxi-trips`
- Get the **connection string** from `RootManageSharedAccessKey`

---

## Step 2: Simulate Trip Events

Use Python or any client to send JSON trip data to Event Hub.  
Example event payload:

```json
{
  "ContentData": {
    "vendorID": "V001",
    "tripDistance": 0.5,
    "passengerCount": 5,
    "paymentType": "2"
  }
}
```
## Step 3: Create and Deploy Azure Function
### 3.1 Create Function App
- Name: trip-analyzer-fn
- Runtime: Python 3.10
- OS: Linux
- Plan: Consumption (Serverless)
- Region: Same as Event Hub

### 3.2 Develop Function
Create an Event Hub-triggered Azure Function to analyze trip data. Sample Python logic inspects passenger count, payment type, trip distance to flag interesting trips.

### 3.3 Configure Application Settings
Add AzureWebJobsEventHubConnectionString with Event Hub connection string.

### 3.4 Deploy Using VS Code
Use Azure Functions extension → Deploy to Function App.

## Step 4: Create Logic App Workflow
- 4.1 Trigger: When events are available in Event Hub
- 4.2 Call Azure Function HTTP endpoint with batch data
- 4.3 Parse JSON action
- Use sample response from function to generate schema.

- 4.4 For Each loop over parsed response
- 4.5 Add Condition
    If isInteresting == true:
    Post Interesting or Suspicious Vendor Adaptive Card to Teams

    Else:
    Post Not Interesting Trip Adaptive Card

- 4.6 Microsoft Teams Setup
    Configure Incoming Webhook connector in Teams channel.

    Use Webhook URL in Logic App HTTP action to post cards.

## Step 5: Adaptive Cards JSON Templates
Not Interesting Trip
```json
    {
    "type": "AdaptiveCard",
    "body": [
        {
        "type": "TextBlock",
        "text": "✅ Trip Analyzed - No Issues",
        "weight": "Bolder",
        "size": "Large",
        "color": "Good"
        },
        {
        "type": "FactSet",
        "facts": [
            { "title": "Vendor", "value": "@{items('For_each')?['vendorID']}" },
            { "title": "Distance (mi)", "value": "@{items('For_each')?['tripDistance']}" },
            { "title": "Passengers", "value": "@{items('For_each')?['passengerCount']}" },
            { "title": "Payment", "value": "@{items('For_each')?['paymentType']}" },
            { "title": "Summary", "value": "@{items('For_each')?['summary']}" }
        ]
        }
    ],
    "actions": [],
    "version": "1.2"
    }
```

- Suspicious Vendor Activity(Same structure with “⚠️ Suspicious Vendor Activity Detected” text and insights list)

## Step 6: Testing
- Send simulated trip events to Event Hub.

- Confirm Logic App triggers and posts Adaptive Cards to Teams.

- Verify different scenarios by changing trip details.

## Step 7: Cleanup
- Delete resource group trip-monitoring-rg when done to avoid charges.

- Appendix: Sample Azure Function Response JSON for Parse JSON Schema
``` json
    [
    {
        "vendorID": "V001",
        "tripDistance": 0.5,
        "passengerCount": 5,
        "paymentType": "2",
        "summary": "Group ride and cash payment",
        "isInteresting": true,
        "insights": ["GroupRide", "CashPayment"]
    },
    {
        "vendorID": "V002",
        "tripDistance": 12.3,
        "passengerCount": 2,
        "paymentType": "1",
        "summary": "Long trip with card payment",
        "isInteresting": true,
        "insights": ["LongTrip"]
    },
    {
        "vendorID": "V003",
        "tripDistance": 3.1,
        "passengerCount": 1,
        "paymentType": "1",
        "summary": "Regular trip",
        "isInteresting": false,
        "insights": []
    }
    ]  
```