
import jwt from "jsonwebtoken";

import prisma from "../database/prisma.js";
import env from "../config/env.js";

export const authenticate = async (req, res, next) => {

    // 1. Extract Authorization header
    const authHeader = req.headers.authorization;

    if (!authHeader) {
        return res.status(401).json({
            success: false,
            message: "Authentication token required"
        });
    }

    // 2. Extract Bearer token
    const match = authHeader.match(/^Bearer\s+(\S+)$/i);

    if (!match) {
        return res.status(401).json({
            success: false,
            message: "Invalid authorization header format"
        });
    }

    const token = match[1];

    // 3. Verify JWT
    let decoded;

    try {
        decoded = jwt.verify(token, env.JWT_SECRET);

        // Ensure the decoded payload has a valid user ID
        if (
            typeof decoded !== "object" ||
            !Number.isSafeInteger(decoded.userId) ||
            decoded.userId <= 0
        ) {
            return res.status(401).json({
                success: false,
                message: "Invalid authentication token"
            });
        }

    } catch (error) {
        return res.status(401).json({
            success: false,
            message: "Invalid or expired authentication token"
        });
    }

    // 4. Verify that the user still exists in the database
    try {
        const user = await prisma.user.findUnique({
            where: {
                id: decoded.userId
            },
            select: {
                id: true,
                role: true
            }
        });

        if (!user) {
            return res.status(401).json({
                success: false,
                message: "User account no longer exists"
            });
        }

        // 5. Attach verified database user to request
        req.user = {
            id: user.id,
            role: user.role
        };

        // 6. Continue to the next middleware/controller
        return next();

    } catch (error) {
        // Database errors should reach centralized error handler
        return next(error);
    }
};
