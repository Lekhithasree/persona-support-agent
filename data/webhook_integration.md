# Webhook Integration Guide

## Webhook Delivery Failure
Webhook failures usually happen because the customer endpoint is unavailable, returns a non-2xx status code, or times out.

Troubleshooting steps:
1. Confirm the webhook endpoint is publicly reachable.
2. Check whether the endpoint returns HTTP 200, 201, or 204.
3. Verify the webhook secret.
4. Review server logs for timeout or validation errors.
5. Retry the webhook event from the dashboard.

## Webhook Security
Customers should verify webhook signatures before trusting incoming webhook payloads.
