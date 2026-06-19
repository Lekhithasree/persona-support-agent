# API Troubleshooting Guide

## 401 Unauthorized Error
A 401 Unauthorized error usually means the API request is missing a valid authentication token.

Steps to fix:
1. Confirm the Authorization header is included.
2. Use the format: Authorization: Bearer YOUR_API_TOKEN
3. Check whether the token is expired.
4. Generate a new API key from the developer dashboard if needed.
5. Confirm the request is being sent to the correct production endpoint.

## 403 Forbidden Error
A 403 Forbidden error means the user or API key does not have permission to access the requested resource.

Steps to fix:
1. Check the role permissions of the API key.
2. Confirm the account has access to the requested feature.
3. Contact support if the permissions were recently changed.

## 500 Internal Server Error
A 500 error means the server could not process the request.

Steps to fix:
1. Retry the request after a few minutes.
2. Check the status page for service incidents.
3. Review request payload formatting.
4. If the issue continues, provide request ID, timestamp, endpoint, and logs to support.
