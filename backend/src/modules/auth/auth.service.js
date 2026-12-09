
import bcrypt from "bcrypt";
import jwt from "jsonwebtoken";

import prisma from "../../database/prisma.js";
import env from "../../config/env.js";

const SALT_ROUNDS = 12;

// Register user
export const registerUser = async (userData) => {
    const { email, password, name } = userData;

    // Normalize email
    const normalizedEmail = email.trim().toLowerCase();

    // Check whether email already exists
    const existingUser = await prisma.user.findUnique({
        where: { email: normalizedEmail }
    });

    if (existingUser) {
        const error = new Error("Email already registered");
        error.statusCode = 409;
        throw error;
    }

    // Hash password
    const passwordHash = await bcrypt.hash(
        password,
        SALT_ROUNDS
    );

    try {
        // Create user in database
        const user = await prisma.user.create({
            data: {
                name: name.trim(),
                email: normalizedEmail,
                passwordHash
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

    } catch (error) {

        // Handle concurrent duplicate registrations
        if (error.code === "P2002") {
            const conflict = new Error("Email already registered");
            conflict.statusCode = 409;
            throw conflict;
        }

        throw error;
    }
};


// Login user
export const loginUser = async (userData) => {
    const { email, password } = userData;

    const normalizedEmail = email.trim().toLowerCase();

    // Find user by email
    const user = await prisma.user.findUnique({
        where: { email: normalizedEmail }
    });

    // Generic error prevents revealing whether an account exists
    if (!user) {
        const error = new Error("Invalid email or password");
        error.statusCode = 401;
        throw error;
    }

    // Compare submitted password with stored hash
    const passwordMatch = await bcrypt.compare(
        password,
        user.passwordHash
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
