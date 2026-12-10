# Understanding the HTTP lifecycle:
## when a request enters backend

Request lifecycle — how a request travels through your application.

Middleware — how requests are intercepted and processed.

Routing — how Express decides which function handles a request.

Controllers — where request-handling logic belongs.

Services — where business logic belongs.

## MiddleWare

app.use(express.json());

// Custom request logger middleware
app.use((req, res, next) => {
    console.log(`${req.method} ${req.url}`);

    next();
});

Basically middleware are small semi-programs that sits in the front of the backend system... like a tool gate
can be used for validation and verification 
can be used to add update the incomming packet.
can be stacked together for more functions like :

//Custom Middleware
app.use((req, res, next) => {
    console.log(`${req.method} , ${req.url}`);
    next();
});

app.use((req, res, next) => {
    console.log("Middleware 2: Processing request");
    next();
});

app.use((req, res, next) => {
    console.log("Middleware 1: Request received");
    next();
});

## Application-level MiddleWare and Router-level MiddleWare

Yes. In Express.js, we commonly distinguish between two broad categories of middleware based on where and how they're applied:

## 1. Application-level middleware

Middleware attached directly to the Express application using `app.use()` or HTTP method-specific methods.

Example:

```
app.use(express.json());

app.use((req, res, next) => {
    console.log("Request received");
    next();
});
```

This middleware can run for requests reaching the application, depending on its mounting path and order.

## 2. Router-level middleware

Middleware attached to an Express Router instance using `router.use()`.

Example:

```
const userRouter = express.Router();

userRouter.use((req, res, next) => {
    console.log("User router accessed");
    next();
});

userRouter.get("/", (req, res) => {
    res.send("Users");
});
```

This middleware applies within that router, rather than being globally registered on the application.


## 3. Important clarification

There are actually more middleware categories in Express:

1. Application-level middleware.
2. Router-level middleware.
3. Error-handling middleware.
4. Built-in middleware.
5. Third-party middleware.

The first two describe where middleware is attached. The others describe its purpose or origin.

For your cardiovascular XAI backend, you'll eventually use all five.

For example:

- `express.json()` → Built-in middleware.
- `authenticate.js` → Custom application/router-level middleware.
- `errorHandler.js` → Error-handling middleware.
- `cors` → Third-party middleware.


## overall packet flow
Browser
   |
   v
Express Backend
   |
   v
Authentication Middleware
   |
   v
Prediction Router
   |
   v
Prediction Controller
   |
   v
ML Service (Python)
   |
   v
Database
   |
   v
Response to Browser

Component	                Responsibility
Express middleware	        Processes requests inside Express
Router	                    Directs requests to appropriate route handlers
API gateway	                Routes and manages requests across backend services
Authentication middleware	Verifies user identity
Rate limiter	            Controls request frequency
Controller	                Handles application-level request logic

# Routing

## Basic Routing Syntax:

app.get("/", (req, res) => {
    res.send("Home Page");
});

app.post("/login", (req, res) => {
    res.send("Login Request Received");
});

app.put("/user", (req, res) => {
    res.send("User Updated");
});

app.delete("/user", (req, res) => {
    res.send("User Deleted");
});

## Understanding Route Parameters
app.get("/users/:id", (req, res) => {
    const userId = req.params.id; `request operation is done here`

    res.json({              `response operation is done here with an output in .json({})`
        message: "User retrieved", 
        id: userId
    }); 
});

## Request object (req)
The request object contains information about an incoming HTTP request.

Think of it as the incoming data container.
Property	    Purpose	                                                    Example
req.params	    Access URL path parameters	                                /users/10
req.query	    Access URL query parameters	                                ?page=2
req.body	    Access submitted request data	                            JSON payload
req.headers	    Access HTTP request headers	                                Authorization token
req.method	    Get HTTP method	                                            GET, POST
req.url	        Get requested URL	                                        /api/users
req.path	    Get URL path	                                            /api/users
req.ip	        Get client IP address (subject to proxy configuration)	    Client IP
req.cookies	    Access parsed cookies (requires cookie-parser middleware)	Session cookie

example: 

app.post("/users", (req, res) => {

    const username = req.body.username;
    const userId = req.params.id;
    const page = req.query.page;

    console.log(req.headers);
    console.log(req.method);
});

## Response object (res)
The response object provides methods to construct and send an HTTP response to the client.

Think of it as the outgoing data container.
Method	            Purpose	                                        Example
res.send()	        Send a response	                                res.send("Hello")
res.json()	        Send JSON response	                            res.json({status:"OK"})
res.status()	    Set HTTP status code	                        res.status(200)
res.redirect()	    Redirect client to another URL	                res.redirect("/login")
res.set()	        Set response headers	                        res.set("X-App", "API")
res.cookie()	    Set a cookie	                                res.cookie("token", value)
res.clearCookie()	Clear a cookie	                                res.clearCookie("token")
res.sendStatus()	Set status and send its standard message	    res.sendStatus(404)
res.end()	        End response without sending a body	            res.end()

# /backend/src/routes

## express router
express.Router() creates a separate routing instance that behaves like a mini Express application.
It allows you to group related routes into independent modules.

## ES Modules
The concept is called ES Modules (ESM). It allows you to split your JavaScript application into multiple files and share functionality between them.

Let's understand it from your Express project.
1. Why do we export?
Imagine you create a router in:

src/routes/user.routes.js
import express from "express";

const router = express.Router();

router.get("/", (req, res) => {
    res.json({
        message: "Users route"
    });
});

export default router;


Now, your app.js needs access to this router.

But JavaScript files have their own module scope. Variables declared inside user.routes.js aren't automatically available in app.js.

That's why we export.

Export = Make something available outside its current module.

## Default vs Named exports
Feature	        Default export	                    Named export
Syntax	        export default value	            export const value = ...
Number          per module One	                    Multiple
Import name	    Can be chosen freely	            Must match (unless aliased)
Import syntax	import router from "./router.js"	import { functionName } from "./file.js"
Curly braces	Not required	                    Required

Name Export when the file needs to expose multiple seperate content

### Concept	What you need to understand
ES modules	            import, export, default and named exports (modules made by user)
Express Router	        Separating API endpoints into individual files
Controllers	            Handling HTTP requests and responses
Services	            Implementing application logic
Middleware	            Executing logic before or after route handlers
Prisma	                Communicating with PostgreSQL
JWT	                    Authenticating users
Password hashing	    Securely storing passwords
Async/await         	Handling asynchronous database and network operations

## Controllers

A controller sits between the router and service.

Its responsibilities are:
1. Receive the HTTP request.
2. Extract information from req.
3. Call the appropriate service function.
4. Send an HTTP response using res.

### important terms

export	        Makes controller accessible to router
const result	Declares a variable
async	        Allows the function to use await
await	        Waits for the service Promise
req.body	    Contains data sent by frontend
res.json()	    Sends the response to frontend
next(error)	    Passes an error to Express error middleware

Notice the distinction:
- req.body receives data from the frontend.
- await waits for asynchronous operations, such as database queries.
- res.json() sends data back to the frontend.


## Authentication request flow
POST /api/auth/login
        |
        v
auth.routes.js
        |
        v
loginController()
        |
        v
loginUser() [auth.service.js]
        |
        v
Prisma / PostgreSQL
        |
        v
JWT generation
        |
        v
JSON response

## Users request flow
GET /api/users/:id
        |
        v
user.routes.js
        |
        v
getUserById()
        |
        v
getUserByIdService() [user.service.js]
        |
        v
Prisma / PostgreSQL
        |
        v
JSON response