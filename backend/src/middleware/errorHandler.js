
import env from "../config/env.js";

export const errorHandler = (err, req, res, next) => {

    // Log errors for backend debugging
    console.error(err);

    let statusCode = err.statusCode || 500;
    let message = err.message || "Internal server error";

    // Prisma unique constraint violation
    if (err.code === "P2002") {
        statusCode = 409;
        message = "A record with this information already exists";
    }

    // Prisma record not found
    if (err.code === "P2025") {
        statusCode = 404;
        message = "Requested resource not found";
    }

    // Prevent accidental exposure of internal errors
    if (statusCode >= 500) {
        message = "Internal server error";
    }

    return res.status(statusCode).json({
        success: false,
        message,

        // Show debugging information only in development
        ...(env.NODE_ENV === "development" && {
            stack: err.stack
        })
    });
};
