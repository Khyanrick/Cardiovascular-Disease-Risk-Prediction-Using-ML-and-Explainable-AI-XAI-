
import express from "express";

// Routes
import userRoutes from "./routes/user.routes.js";
import authRoutes from "./routes/auth.routes.js";
import predictionRoutes from "./routes/prediction.routes.js";


// Error handler
import { errorHandler } from "./middleware/errorHandler.js";

const app = express();


// 1. Built-in middleware
app.use(express.json());


// 2. Custom middleware

// Request logger
app.use((req, res, next) => {
    console.log(`${req.method} ${req.url}`);
    next();
});

// Attach request timestamp
app.use((req, res, next) => {
    req.requestTime = new Date().toISOString();
    next();
});


// 3. Health check routes
app.get("/api/health", (req, res) => {
    return res.status(200).json({
        success: true,
        message: "Backend is running",
        requestTime: req.requestTime
    });
});

app.get("/status", (req, res) => {
    return res.status(200).json({
        status: "running"
    });
});


// 4. API routes
app.use("/api/auth", authRoutes);
app.use("/api/users", userRoutes);
app.use("/api/predictions", predictionRoutes);


// 5. Handle unknown routes
app.use((req, res, next) => {
    const error = new Error(`Route not found: ${req.method} ${req.originalUrl}`);
    error.statusCode = 404;
    next(error);
});


// 6. Centralized error handler (must be last)
app.use(errorHandler);


export default app;
