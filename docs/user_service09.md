

# **1. What kind of authentication are we implementing?**

We're implementing **stateless, token-based authentication using JWT (JSON Web Tokens)**, with password hashing using bcrypt.

The architecture looks like this:

**Authentication lifecycle**

**1. User registration**

Email + Password + Name

**2. Password hashing**

bcrypt generates a secure password hash

**3. Database storage**

Prisma stores the user and password hash in PostgreSQL

**4. User login**

Email + Password

**5. Password verification**

bcrypt compares the supplied password against the stored hash

**6. JWT generation**

Server generates a signed access token

**7. Authenticated requests**

Client sends JWT in Authorization header

**8. JWT verification**

Middleware verifies token and identifies user

This is a stateless authentication approach because the server doesn't need to maintain a traditional server-side login session for every authenticated request.

# **2. Understand the algorithms**

Let's examine each important function.

## **A. Registration —&#x20;**`registerUser()`

**Objective:** Create a new account securely.

The algorithm:

1. Receive user information: name, email and password.
2. Check PostgreSQL for an existing account with the same email.
3. If the email already exists, reject registration.
4. Hash the password using bcrypt.
5. Insert the new user into PostgreSQL using Prisma.
6. Generate a JWT if your registration implementation automatically logs the user in.
7. Return the appropriate response.

The password hashing process:

**Original password**

`MyPassword123`

bcrypt hashing + salt

**Password hash**

`$2b$12$...`

**PostgreSQL**

Stores the hash, not the original password.

bcrypt is a deliberately slow password-hashing algorithm based on the Blowfish cipher.

Unlike ordinary hashing algorithms such as SHA-256, bcrypt is designed to make password guessing computationally expensive.

## **B. Login —&#x20;**`loginUser()`

**Objective:** Verify the user's identity and issue an authentication token.

Algorithm:

1. Receive email and password.
2. Find the user using `prisma.user.findUnique()`.
3. If no user exists, reject login.
4. Retrieve the stored password hash.
5. Compare the supplied password against the stored hash using `bcrypt.compare()`.
6. If they match, generate a JWT.
7. Return the token and user information.

Example:

```
const isPasswordValid = await bcrypt.compare(
    password,
    user.password
);

if (!isPasswordValid) {
    throw new Error("Invalid credentials");
}
```

Notice that we don't decrypt the stored password.

bcrypt uses the salt and hashing parameters embedded in the stored hash to verify the candidate password.

## **C. JWT generation —&#x20;**`jwt.sign()`

**Objective:** Create a digitally signed token representing an authenticated user.

Example:

```
const token = jwt.sign(
    {
        userId: user.id,
        role: user.role
    },
    env.JWT_SECRET,
    {
        expiresIn: "1d"
    }
);
```

A JWT consists of three parts:

HEADER

PAYLOAD

SIGNATURE

Conceptual JWT structure

`xxxxx.yyyyy.zzzzz`

**Header**

Specifies the signing algorithm and token type.

**Payload**

Contains claims such as user ID, role and expiration time.

**Signature**

Verifies that the token has not been modified and was signed using the expected secret.

Important: JWT payloads are encoded, not encrypted. Never put passwords or sensitive patient information inside them.

## **D. Authentication middleware —&#x20;**`authenticate()`

**Objective:** Verify whether an incoming request carries a valid authentication token.

This is what protects your API endpoints.

Example request:

```
GET /api/users/me HTTP/1.1
Host: localhost:3000
Authorization: Bearer eyJhbGciOiJIUzI1Ni...
```

Algorithm:

1. Read the `Authorization` header.
2. Check whether it contains a Bearer token.
3. Extract the JWT.
4. Verify its signature using `jwt.verify()`.
5. Check its expiration.
6. Extract the user ID from the verified payload.
7. Attach the authenticated user's information to `req.user`.
8. Call `next()` to allow the request to continue.

Conceptually:

```
const decoded = jwt.verify(token, env.JWT_SECRET);

req.user = decoded;

next();
```

If verification fails, the middleware returns an HTTP 401 Unauthorized response.

## **E. Authorization — Role-based access control (RBAC)**

Authentication and authorization are two different things.

| Authentication              | Authorization               |
| --------------------------- | --------------------------- |
| Who are you?                | What can you access?        |
| Verifies JWT                | Checks permissions          |
| Identifies user             | Checks user role            |
| Usually HTTP 401 on failure | Usually HTTP 403 on failure |

For example, in your project:

- A normal user can access their own prediction history.
- An administrator can access authorized user-management functions.
- A normal user cannot access another user's private medical prediction history.

We will implement role-based authorization separately.

# **3. Now, the five functions in&#x20;**`user.service.js`

These functions are database-management operations, not authentication algorithms.

| Function              | Algorithm                                            |
| --------------------- | ---------------------------------------------------- |
| `getUserProfile()`    | Find one user by their unique ID                     |
| `updateUserProfile()` | Check email uniqueness, then update permitted fields |
| `getAllUsers()`       | Retrieve all users, excluding passwords              |
| `getUserById()`       | Find one user by ID, excluding passwords             |
| `deleteUserAccount()` | Permanently delete the user's database record        |

Let's understand two particularly important ones.

`updateUserProfile()`

```
if (email) {
    const existingUser = await prisma.user.findUnique({
        where: { email }
    });

    if (existingUser && existingUser.id !== userId) {
        throw new Error("Email is already registered");
    }
}
```

Why compare IDs?

Suppose your account is:

```
ID: 101
Email: user@example.com
```

You update your profile but retain the same email.

The database finds your existing email. However, the ID matches your own ID, so the update is allowed.

If another account owns that email, the update is rejected.

`deleteUserAccount()`

```
const deletedUser = await prisma.user.delete({
    where: {
        id: userId
    }
});
```

This permanently removes the database record.

For your cardiovascular project, we must also ensure that related predictions and explanations are handled according to your account-deletion policy. Prisma relation cascade settings will matter here.


**1. Why do we use bcrypt instead of storing plain-text passwords?**

To encrypt passwords so they can be decrypted later

To make password guessing computationally expensive

To generate JWT tokens

**2. What does jwt.verify() actually verify?**

Whether the user exists in PostgreSQL

Whether the password is correct

The JWT signature and its validity, including expiration

**3. A user has a valid JWT. Does that automatically mean they can access the admin endpoint?**

Yes, because the token is valid

No, authorization must also check their permissions

Yes, if the token has not expired

Check answers

**One architectural recommendation:** For this project, eventually consider short-lived access tokens and refresh-token rotation rather than relying on a single long-lived JWT. Also, account deletion should invalidate existing sessions, which a purely stateless JWT system does not automatically accomplish. We can design that properly when we finalize authentication.