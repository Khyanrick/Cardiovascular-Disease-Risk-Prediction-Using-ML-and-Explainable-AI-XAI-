
We'll implement registration, login, JWT authentication, and role-based authorization using your existing Node.js + Express + Prisma architecture.

# **1. Auth module structure**

Inside `backend/src/`, use this structure:

```
src/
├── modules/
│   └── auth/
│       ├── auth.controller.js
│       └── auth.service.js
├── middleware/
│   ├── authenticate.js
│   ├── authorize.js
│   └── errorHandler.js
├── routes/
│   └── auth.routes.js
├── database/
│   └── prisma.js
└── config/
    └── env.js
```

We'll retain your existing controller and service files and add the two authorization-related middleware files.

# **2. Prisma database client**

**File:&#x20;**`src/database/prisma.js`

If you already have this file, replace its contents with:

```

import { PrismaClient } from "@prisma/client";

const prisma = new PrismaClient();

export default prisma;

```

# **3. Authentication service**

This is where the actual registration and login business logic happens.

**File:&#x20;**`src/modules/auth/auth.service.js`

```

import bcrypt from "bcrypt";
import jwt from "jsonwebtoken";

import prisma from "../../database/prisma.js";
import env from "../../config/env.js";

export const registerUser = async (userData) => {
    const { email, password, name } = userData;

    // Check whether the email is already registered
    const existingUser = await prisma.user.findUnique({
        where: { email }
    });

    if (existingUser) {
        const error = new Error("Email already registered");
        error.statusCode = 409;
        throw error;
    }

    // Hash the password before storing it
    const hashedPassword = await bcrypt.hash(password, 12);

    // Create the user
    const user = await prisma.user.create({
        data: {
            name,
            email,
            password: hashedPassword
        },
        select: {
            id: true,
            name: true,
            email: true,
            role: true,
            createdAt: true
        }
    });

    return user;
};


export const loginUser = async (userData) => {
    const { email, password } = userData;

    // Find user by email
    const user = await prisma.user.findUnique({
        where: { email }
    });

    if (!user) {
        const error = new Error("Invalid email or password");
        error.statusCode = 401;
        throw error;
    }

    // Compare submitted password with stored password hash
    const passwordMatch = await bcrypt.compare(
        password,
        user.password
    );

    if (!passwordMatch) {
        const error = new Error("Invalid email or password");
        error.statusCode = 401;
        throw error;
    }

    // Generate JWT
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

    return {
        user: {
            id: user.id,
            name: user.name,
            email: user.email,
            role: user.role
        },
        token
    };
};

```

**Important:** This implementation assumes your Prisma model is called `User`, with `id`, `name`, `email`, `password`, `role`, and `createdAt` fields. We'll align these names with your actual schema during review.

# **4. Authentication controller**

The controller receives HTTP requests, calls the service, and sends responses. It should not contain database queries or password hashing logic.

**File:&#x20;**`src/modules/auth/auth.controller.js`

```

import {
    loginUser,
    registerUser
} from "./auth.service.js";

export const registerController = async (req, res, next) => {
    try {
        const result = await registerUser(req.body);

        return res.status(201).json({
            success: true,
            message: "Registration successful",
            data: result
        });
    } catch (error) {
        next(error);
    }
};

export const loginController = async (req, res, next) => {
    try {
        const result = await loginUser(req.body);

        return res.status(200).json({
            success: true,
            message: "Login successful",
            data: result
        });
    } catch (error) {
        next(error);
    }
};

```

# **5. Auth routes**

**File:&#x20;**`src/routes/auth.routes.js`

```

import express from "express";

import {
    registerController,
    loginController
} from "../modules/auth/auth.controller.js";

const authRouter = express.Router();

authRouter.post("/register", registerController);
authRouter.post("/login", loginController);

export default authRouter;

```

Make sure your `app.js` mounts the router:

```
import authRoutes from "./routes/auth.routes.js";

app.use("/api/auth", authRoutes);
```

Your endpoints will be:

| Method | Endpoint             | Purpose                        |
| ------ | -------------------- | ------------------------------ |
| POST   | `/api/auth/register` | Create an account              |
| POST   | `/api/auth/login`    | Authenticate and receive a JWT |

# **6. Authentication middleware**

This middleware protects routes by checking the JWT sent by the client.

**File:&#x20;**`src/middleware/authenticate.js`

```

import jwt from "jsonwebtoken";

export const authenticate = (req, res, next) => {
    try {
        const authHeader = req.headers.authorization;

        // Check whether Authorization header exists
        if (!authHeader || !authHeader.startsWith("Bearer ")) {
            return res.status(401).json({
                success: false,
                message: "Authentication token required"
            });
        }

        // Extract token from: Bearer <token>
        const token = authHeader.split(" ")[1];

        // Verify token
        const decoded = jwt.verify(
            token,
            process.env.JWT_SECRET
        );

        // Attach authenticated user information to request
        req.user = {
            id: decoded.userId,
            role: decoded.role
        };

        next();

    } catch (error) {
        return res.status(401).json({
            success: false,
            message: "Invalid or expired authentication token"
        });
    }
};

```

The important part is:

```
req.user = {
    id: decoded.userId,
    role: decoded.role
};
```

After successful authentication, controllers can access the authenticated user's information through `req.user`.

# **7. Authorization middleware**

Authentication tells us who the user is. Authorization checks whether that user has permission to perform an action.

For example:

- A normal user can view their own prediction history.
- An admin can access administrative endpoints.

**File:&#x20;**`src/middleware/authorize.js`

```

export const authorize = (...allowedRoles) => {
    return (req, res, next) => {

        // Authentication middleware must run first
        if (!req.user) {
            return res.status(401).json({
                success: false,
                message: "Authentication required"
            });
        }

        // Check user's role
        if (!allowedRoles.includes(req.user.role)) {
            return res.status(403).json({
                success: false,
                message: "You do not have permission to access this resource"
            });
        }

        next();
    };
};

```

This is a reusable middleware. For example:

```
authorize("ADMIN")
```

allows only users whose role is `ADMIN`.

# **8. Protecting routes**

Let's create an example protected route.

**File:&#x20;**`src/routes/user.routes.js`

```

import express from "express";

import { authenticate } from "../middleware/authenticate.js";
import { authorize } from "../middleware/authorize.js";

const userRouter = express.Router();

// Any authenticated user can access this
userRouter.get("/profile", authenticate, (req, res) => {
    res.status(200).json({
        success: true,
        message: "Authenticated user profile",
        user: req.user
    });
});

// Only administrators can access this
userRouter.get(
    "/admin",
    authenticate,
    authorize("ADMIN"),
    (req, res) => {
        res.status(200).json({
            success: true,
            message: "Welcome administrator"
        });
    }
);

export default userRouter;

```

Mount it in `app.js`:

```
import userRoutes from "./routes/user.routes.js";

app.use("/api/users", userRoutes);
```

Notice the order:

```
authenticate,
authorize("ADMIN"),
controller
```

Authentication must happen before authorization.

# **9. Environment variables**

Your JWT secret must be available to both the login service and authentication middleware.

In `auth.service.js`, replace:

```
import env from "../../config/env.js";
```

with:

```
import "../../config/env.js";
```

And replace `env.JWT_SECRET` with `process.env.JWT_SECRET`.

Also add this import at the top of `authenticate.js`:

```
import "../config/env.js";
```

Your `.env` file should contain:

```
JWT_SECRET=your_long_random_secret_at_least_32_characters
```

Use a genuinely random secret rather than the example text.

# **10. Required Prisma user fields**

The service currently assumes that your Prisma `User` model contains these fields:

| Field       | Purpose                              |
| ----------- | ------------------------------------ |
| `id`        | Unique user identifier               |
| `name`      | User's name                          |
| `email`     | Unique login email                   |
| `password`  | Bcrypt password hash                 |
| `role`      | User role, such as `USER` or `ADMIN` |
| `createdAt` | Account creation timestamp           |

If your schema uses different field names, the service queries must be adjusted accordingly. Don't blindly replace your existing schema.

# **11. Authentication request flow**

**Frontend**

Sends email and password

**Auth Router**

/register or /login

**Auth Controller**

Handles HTTP request and response

**Auth Service**

bcrypt + JWT + business logic

**Prisma ORM**

Database operations

**PostgreSQL**

Stores user information and password hashes

After login, the frontend receives a JWT. It sends that token in the `Authorization` header when accessing protected endpoints:

```
Authorization: Bearer YOUR_JWT_TOKEN
```
