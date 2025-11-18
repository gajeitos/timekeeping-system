# Timekeeping System API Documentation

This document provides detailed information about the Timekeeping System API. This API is used to manage users, locations, time entries, and generate reports.

## Authentication

The API uses JWT for authentication. To authenticate, you need to obtain a JWT token by sending a POST request to the `/api/v1/auth/login` endpoint with your email and password. The token must be included in the `Authorization` header of all subsequent requests as a Bearer token.

`Authorization: Bearer <token>`

## Basic Flows

### User Clock In and Clock Out

```mermaid
sequenceDiagram
    participant User
    participant API
    User->>API: POST /api/v1/time-entries/clock-in (QR code, location)
    API-->>User: 201 Created (time entry created)
    User->>API: POST /api/v1/time-entries/clock-out (QR code, location)
    API-->>User: 200 OK (time entry updated)
```

### Admin Manages Users

```mermaid
sequenceDiagram
    participant Admin
    participant API
    Admin->>API: GET /api/v1/users
    API-->>Admin: 200 OK (list of users)
    Admin->>API: POST /api/v1/users (user data)
    API-->>Admin: 201 Created (user created)
    Admin->>API: PUT /api/v1/users/{user_id} (updated user data)
    API-->>Admin: 200 OK (user updated)
    Admin->>API: DELETE /api/v1/users/{user_id}
    API-->>Admin: 204 No Content (user deleted)
```

## API Reference
### Authentication

#### Login

`POST /api/v1/auth/login`

Authenticate user and return JWT tokens

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/LoginRequest`

     ```json
     {
       "properties": {
         "email": {
           "type": "string",
           "format": "email",
           "title": "Email"
         },
         "password": {
           "type": "string",
           "title": "Password"
         }
       },
       "type": "object",
       "required": [
         "email",
         "password"
       ],
       "title": "LoginRequest"
     }
     ```

   * Example:

     ```json
     {
       "email": "user@example.com",
       "password": "string"
     }
     ```

##### Responses

* `200`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/TokenResponse`

         ```json
         {
           "properties": {
             "access_token": {
               "type": "string",
               "title": "Access Token"
             },
             "refresh_token": {
               "type": "string",
               "title": "Refresh Token"
             },
             "token_type": {
               "type": "string",
               "title": "Token Type",
               "default": "bearer"
             },
             "expires_in": {
               "type": "integer",
               "title": "Expires In"
             }
           },
           "type": "object",
           "required": [
             "access_token",
             "refresh_token",
             "expires_in"
           ],
           "title": "TokenResponse"
         }
         ```

       * Example:

         ```json
         {
           "access_token": "string",
           "refresh_token": "string",
           "token_type": "string",
           "expires_in": 1
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Refresh Token

`POST /api/v1/auth/refresh`

Refresh access token using refresh token

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/RefreshTokenRequest`

     ```json
     {
       "properties": {
         "refresh_token": {
           "type": "string",
           "title": "Refresh Token"
         }
       },
       "type": "object",
       "required": [
         "refresh_token"
       ],
       "title": "RefreshTokenRequest"
     }
     ```

   * Example:

     ```json
     {
       "refresh_token": "string"
     }
     ```

##### Responses

* `200`: Successful Response
   * `application/json`
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Logout

`POST /api/v1/auth/logout`

Logout user (client should discard tokens)
In production, consider implementing token blacklist

##### Responses

* `204`: Successful Response

### User Management

#### List Users

`GET /api/v1/users`

Get list of users (Admin only)
Supports pagination, filtering by role and active status, and search

##### Parameters

| Name | In | Description | Required | Schema |
|---|---|---|---|---|
| page | query | Page number | false | integer |
| limit | query | Page size | false | integer |
| role | query | User role | false | string |
| is_active | query | User status | false | boolean |
| search | query | Search term | false | string |

##### Responses

* `200`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/UsersListResponse`

         ```json
         {
           "properties": {
             "users": {
               "items": {
                 "$ref": "#/components/schemas/UserResponse"
               },
               "type": "array",
               "title": "Users"
             },
             "total": {
               "type": "integer",
               "title": "Total"
             },
             "page": {
               "type": "integer",
               "title": "Page"
             },
             "limit": {
               "type": "integer",
               "title": "Limit"
             }
           },
           "type": "object",
           "required": [
             "users",
             "total",
             "page",
             "limit"
           ],
           "title": "UsersListResponse"
         }
         ```

       * Example:

         ```json
         {
           "users": [
             {
               "email": "user@example.com",
               "first_name": "string",
               "last_name": "string",
               "role": "employee",
               "id": 1,
               "is_active": true,
               "created_at": "2024-01-01T12:00:00Z",
               "updated_at": "2024-01-01T12:00:00Z"
             }
           ],
           "total": 1,
           "page": 1,
           "limit": 20
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Create User

`POST /api/v1/users`

Create a new user (Admin only)

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/UserCreate`

     ```json
     {
       "properties": {
         "email": {
           "type": "string",
           "format": "email",
           "title": "Email"
         },
         "first_name": {
           "type": "string",
           "title": "First Name"
         },
         "last_name": {
           "type": "string",
           "title": "Last Name"
         },
         "role": {
           "$ref": "#/components/schemas/UserRole",
           "default": "employee"
         },
         "password": {
           "type": "string",
           "title": "Password"
         }
       },
       "type": "object",
       "required": [
         "email",
         "first_name",
         "last_name",
         "password"
       ],
       "title": "UserCreate"
     }
     ```

   * Example:

     ```json
     {
       "email": "user@example.com",
       "first_name": "string",
       "last_name": "string",
       "role": "employee",
       "password": "string"
     }
     ```

##### Responses

* `201`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/UserResponse`

         ```json
         {
           "properties": {
             "email": {
               "type": "string",
               "format": "email",
               "title": "Email"
             },
             "first_name": {
               "type": "string",
               "title": "First Name"
             },
             "last_name": {
               "type": "string",
               "title": "Last Name"
             },
             "role": {
               "$ref": "#/components/schemas/UserRole",
               "default": "employee"
             },
             "id": {
               "type": "integer",
               "title": "Id"
             },
             "is_active": {
               "type": "boolean",
               "title": "Is Active"
             },
             "created_at": {
               "type": "string",
               "format": "date-time",
               "title": "Created At"
             },
             "updated_at": {
               "type": "string",
               "format": "date-time",
               "title": "Updated At"
             }
           },
           "type": "object",
           "required": [
             "email",
             "first_name",
             "last_name",
             "id",
             "is_active",
             "created_at",
             "updated_at"
           ],
           "title": "UserResponse"
         }
         ```

       * Example:

         ```json
         {
           "email": "user@example.com",
           "first_name": "string",
           "last_name": "string",
           "role": "employee",
           "id": 1,
           "is_active": true,
           "created_at": "2024-01-01T12:00:00Z",
           "updated_at": "2024-01-01T12:00:00Z"
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

### Location Management

#### List Locations

`GET /api/v1/locations`

Get list of all locations (Admin only)

##### Parameters

| Name | In | Description | Required | Schema |
|---|---|---|---|---|
| is_active | query | Location status | false | boolean |

##### Responses

* `200`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/LocationsListResponse`

         ```json
         {
           "properties": {
             "locations": {
               "items": {
                 "$ref": "#/components/schemas/LocationResponse"
               },
               "type": "array",
               "title": "Locations"
             }
           },
           "type": "object",
           "required": [
             "locations"
           ],
           "title": "LocationsListResponse"
         }
         ```

       * Example:

         ```json
         {
           "locations": [
             {
               "name": "string",
               "address": "string",
               "latitude": 0,
               "longitude": 0,
               "radius_meters": 50,
               "id": 1,
               "is_active": true,
               "created_at": "2024-01-01T12:00:00Z",
               "updated_at": "2024-01-01T12:00:00Z"
             }
           ]
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Create Location

`POST /api/v1/locations`

Create a new location (Admin only)

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/LocationCreate`

     ```json
     {
       "properties": {
         "name": {
           "type": "string",
           "title": "Name"
         },
         "address": {
           "type": "string",
           "title": "Address"
         },
         "latitude": {
           "type": "number",
           "title": "Latitude"
         },
         "longitude": {
           "type": "number",
           "title": "Longitude"
         },
         "radius_meters": {
           "type": "integer",
           "title": "Radius Meters",
           "default": 50
         }
       },
       "type": "object",
       "required": [
         "name",
         "latitude",
         "longitude"
       ],
       "title": "LocationCreate"
     }
     ```

   * Example:

     ```json
     {
       "name": "string",
       "address": "string",
       "latitude": 0,
       "longitude": 0,
       "radius_meters": 50
     }
     ```

##### Responses

* `201`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/LocationResponse`

         ```json
         {
           "properties": {
             "name": {
               "type": "string",
               "title": "Name"
             },
             "address": {
               "type": "string",
               "title": "Address"
             },
             "latitude": {
               "type": "number",
               "title": "Latitude"
             },
             "longitude": {
               "type": "number",
               "title": "Longitude"
             },
             "radius_meters": {
               "type": "integer",
               "title": "Radius Meters",
               "default": 50
             },
             "id": {
               "type": "integer",
               "title": "Id"
             },
             "is_active": {
               "type": "boolean",
               "title": "Is Active"
             },
             "created_at": {
               "type": "string",
               "format": "date-time",
               "title": "Created At"
             },
             "updated_at": {
               "type": "string",
               "format": "date-time",
               "title": "Updated At"
             }
           },
           "type": "object",
           "required": [
             "name",
             "latitude",
             "longitude",
             "id",
             "is_active",
             "created_at",
             "updated_at"
           ],
           "title": "LocationResponse"
         }
         ```

       * Example:

         ```json
         {
           "name": "string",
           "address": "string",
           "latitude": 0,
           "longitude": 0,
           "radius_meters": 50,
           "id": 1,
           "is_active": true,
           "created_at": "2024-01-01T12:00:00Z",
           "updated_at": "2024-01-01T12:00:00Z"
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

### QR Code Management

#### Get Qr Code

`GET /api/v1/locations/{location_id}/qr-code`

Get current active QR code for a location (Admin only)
Generates new one if none exists or if expired

##### Parameters

| Name | In | Description | Required | Schema |
|---|---|---|---|---|
| location_id | path | Location ID | true | integer |

##### Responses

* `200`: Successful Response
   * `application/json`
       * Example:

         ```json
         {
           "qr_code_data": "data:image/png;base64,..."
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Regenerate Qr Code

`POST /api/v1/locations/{location_id}/qr-code/regenerate`

Manually regenerate QR code for a location (Admin only)

##### Parameters

| Name | In | Description | Required | Schema |
|---|---|---|---|---|
| location_id | path | Location ID | true | integer |

##### Responses

* `200`: Successful Response
   * `application/json`
       * Example:

         ```json
         {
           "qr_code_data": "data:image/png;base64,..."
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

### Time Entries

#### Clock In

`POST /api/v1/time-entries/clock-in`

Clock in at a location using QR code

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/ClockInRequest`

     ```json
     {
       "properties": {
         "qr_code_data": {
           "type": "string",
           "title": "Qr Code Data"
         },
         "latitude": {
           "type": "number",
           "title": "Latitude"
         },
         "longitude": {
           "type": "number",
           "title": "Longitude"
         },
         "timestamp": {
           "type": "string",
           "format": "date-time",
           "title": "Timestamp"
         }
       },
       "type": "object",
       "required": [
         "qr_code_data",
         "latitude",
         "longitude",
         "timestamp"
       ],
       "title": "ClockInRequest"
     }
     ```

   * Example:

     ```json
     {
       "qr_code_data": "string",
       "latitude": 0,
       "longitude": 0,
       "timestamp": "2024-01-01T12:00:00Z"
     }
     ```

##### Responses

* `201`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/ClockInResponse`

         ```json
         {
           "properties": {
             "id": {
               "type": "integer",
               "title": "Id"
             },
             "user_id": {
               "type": "integer",
               "title": "User Id"
             },
             "location": {
               "$ref": "#/components/schemas/LocationInfo"
             },
             "clock_in_time": {
               "type": "string",
               "format": "date-time",
               "title": "Clock In Time"
             },
             "status": {
               "type": "string",
               "title": "Status",
               "default": "clocked_in"
             }
           },
           "type": "object",
           "required": [
             "id",
             "user_id",
             "location",
             "clock_in_time"
           ],
           "title": "ClockInResponse"
         }
         ```

       * Example:

         ```json
         {
           "id": 1,
           "user_id": 1,
           "location": {
             "id": 1,
             "name": "string"
           },
           "clock_in_time": "2024-01-01T12:00:00Z",
           "status": "clocked_in"
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

#### Clock Out

`POST /api/v1/time-entries/clock-out`

Clock out from current active time entry using QR code

##### Request Body

* `application/json`
   * Schema: `#/components/schemas/ClockOutRequest`

     ```json
     {
       "properties": {
         "qr_code_data": {
           "type": "string",
           "title": "Qr Code Data"
         },
         "latitude": {
           "type": "number",
           "title": "Latitude"
         },
         "longitude": {
           "type": "number",
           "title": "Longitude"
         },
         "timestamp": {
           "type": "string",
           "format": "date-time",
           "title": "Timestamp"
         },
         "notes": {
           "type": "string",
           "title": "Notes"
         }
       },
       "type": "object",
       "required": [
         "qr_code_data",
         "latitude",
         "longitude",
         "timestamp"
       ],
       "title": "ClockOutRequest"
     }
     ```

   * Example:

     ```json
     {
       "qr_code_data": "string",
       "latitude": 0,
       "longitude": 0,
       "timestamp": "2024-01-01T12:00:00Z",
       "notes": "string"
     }
     ```

##### Responses

* `200`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/ClockOutResponse`

         ```json
         {
           "properties": {
             "id": {
               "type": "integer",
               "title": "Id"
             },
             "clock_in_time": {
               "type": "string",
               "format": "date-time",
               "title": "Clock In Time"
             },
             "clock_out_time": {
               "type": "string",
               "format": "date-time",
               "title": "Clock Out Time"
             },
             "total_hours": {
               "type": "string",
               "title": "Total Hours"
             },
             "status": {
               "type": "string",
               "title": "Status",
               "default": "clocked_out"
             }
           },
           "type": "object",
           "required": [
             "id",
             "clock_in_time",
             "clock_out_time",
             "total_hours"
           ],
           "title": "ClockOutResponse"
         }
         ```

       * Example:

         ```json
         {
           "id": 1,
           "clock_in_time": "2024-01-01T12:00:00Z",
           "clock_out_time": "2024-01-01T13:00:00Z",
           "total_hours": "1:00:00",
           "status": "clocked_out"
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```

### Reports

#### Get Time Summary

`GET /api/v1/reports/summary`

Get time entry summary report
Regular users can only see their own summary
Admins can see any user's summary

##### Parameters

| Name | In | Description | Required | Schema |
|---|---|---|---|---|
| user_id | query | User ID | false | integer |
| start_date | query | Start date | false | string |
| end_date | query | End date | false | string |

##### Responses

* `200`: Successful Response
   * `application/json`
       * Schema: `#/components/schemas/ReportSummaryResponse`

         ```json
         {
           "properties": {
             "user_id": {
               "type": "integer",
               "title": "User Id"
             },
             "user_name": {
               "type": "string",
               "title": "User Name"
             },
             "period": {
               "type": "object",
               "title": "Period"
             },
             "total_hours": {
               "type": "string",
               "title": "Total Hours"
             },
             "total_days_worked": {
               "type": "integer",
               "title": "Total Days Worked"
             },
             "average_hours_per_day": {
               "type": "string",
               "title": "Average Hours Per Day"
             },
             "entries_by_location": {
               "items": {
                 "$ref": "#/components/schemas/LocationSummary-Output"
               },
               "type": "array",
               "title": "Entries By Location"
             }
           },
           "type": "object",
           "required": [
             "user_id",
             "user_name",
             "period",
             "total_hours",
             "total_days_worked",
             "average_hours_per_day",
             "entries_by_location"
           ],
           "title": "ReportSummaryResponse"
         }
         ```

       * Example:

         ```json
         {
           "user_id": 1,
           "user_name": "string",
           "period": {},
           "total_hours": "10:00:00",
           "total_days_worked": 1,
           "average_hours_per_day": "10:00:00",
           "entries_by_location": [
             {
               "location_name": "string",
               "hours": "10:00:00"
             }
           ]
         }
         ```
* `422`: Validation Error
   * `application/json`
       * Schema: `#/components/schemas/HTTPValidationError`

         ```json
         {
           "properties": {
             "detail": {
               "items": {
                 "$ref": "#/components/schemas/ValidationError"
               },
               "type": "array",
               "title": "Detail"
             }
           },
           "type": "object",
           "title": "HTTPValidationError"
         }
         ```

       * Example:

         ```json
         {
           "detail": [
             {
               "loc": [
                 "string",
                 0
               ],
               "msg": "string",
               "type": "string"
             }
           ]
         }
         ```
