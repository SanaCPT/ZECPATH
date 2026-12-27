# ZECPATH Authentication API Documentation


## 1. Signup API

Endpoint:

POST /api/accounts/signup/


Request:

{
 "email":"candidate@test.com",
 "phone":"9876543210",
 "role":"CANDIDATE",
 "password":"Candidate@123"
}


Response:

{
 "success":true,
 "message":"User registered successfully"
}



## 2. Login API

Endpoint:

POST /api/accounts/login/


Request:

{
 "email":"candidate@test.com",
 "password":"Candidate@123"
}


Response:

{
 "access":"JWT token",
 "refresh":"JWT token"
}



## 3. Profile API

Endpoint:

GET /api/accounts/profile/


Authorization:

Bearer Token


Response:

{
 "email":"candidate@test.com",
 "role":"CANDIDATE"
}