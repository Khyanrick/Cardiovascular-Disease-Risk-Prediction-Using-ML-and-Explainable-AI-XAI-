
import prisma from "../../database/prisma.js";
import bcrypt from "bcrypt";

// Get currently authenticated user's profile
export const getUserProfile = async (userId) => {
    const user = await prisma.user.findUnique({
        where: { id: userId },
        select: {
            id: true,
            name: true,
            email: true,
            role: true,
            createdAt: true,
            updatedAt: true
        }
    });

    if (!user) {
        const error = new Error("User not found");
        error.statusCode = 404;
        throw error;
    }

    return user;
};


// Update user profile
export const updateUserProfile = async (userId, userData) => {
    let { name, email } = userData;

    // Normalize provided fields
    if (name !== undefined) {
        name = name.trim();

        if (!name) {
            const error = new Error("Name cannot be empty");
            error.statusCode = 400;
            throw error;
        }
    }

    if (email !== undefined) {
        email = email.trim().toLowerCase();

        if (!email) {
            const error = new Error("Email cannot be empty");
            error.statusCode = 400;
            throw error;
        }
    }

    // Reject empty update requests
    if (name === undefined && email === undefined) {
        const error = new Error("No profile fields provided");
        error.statusCode = 400;
        throw error;
    }

    // Check duplicate email
    if (email !== undefined) {
        const existingUser = await prisma.user.findUnique({
            where: { email }
        });

        if (existingUser && existingUser.id !== userId) {
            const error = new Error("Email is already registered");
            error.statusCode = 409;
            throw error;
        }
    }

    try {
        return await prisma.user.update({
            where: { id: userId },
            data: {
                ...(name !== undefined && { name }),
                ...(email !== undefined && { email })
            },
            select: {
                id: true,
                name: true,
                email: true,
                role: true,
                createdAt: true,
                updatedAt: true
            }
        });

    } catch (error) {
        if (error.code === "P2002") {
            error.statusCode = 409;
            error.message = "Email is already registered";
        }

        if (error.code === "P2025") {
            error.statusCode = 404;
            error.message = "User not found";
        }

        throw error;
    }
};


// Get all registered users (Admin)
export const getAllUsers = async () => {
    return await prisma.user.findMany({
        select: {
            id: true,
            name: true,
            email: true,
            role: true,
            createdAt: true
        },
        orderBy: {
            createdAt: "desc"
        }
    });
};


// Get a specific user by ID (Admin)
export const getUserById = async (userId) => {
    const user = await prisma.user.findUnique({
        where: { id: userId },
        select: {
            id: true,
            name: true,
            email: true,
            role: true,
            createdAt: true
        }
    });

    if (!user) {
        const error = new Error("User not found");
        error.statusCode = 404;
        throw error;
    }

    return user;
};


// Permanently delete a user account
export const deleteUserAccount = async (userId) => {
    try {
        return await prisma.user.delete({
            where: { id: userId },
            select: {
                id: true,
                email: true
            }
        });

    } catch (error) {
        if (error.code === "P2025") {
            error.statusCode = 404;
            error.message = "User not found";
        }

        throw error;
    }
};

//change user password
export const changeUserPassword = async (
    userId,
    currentPassword,
    newPassword
) => {
    const user = await prisma.user.findUnique({
        where: { id: userId },
        select: {
            id: true,
            passwordHash: true
        }
    });

    if (!user) {
        const error = new Error("User not found");
        error.statusCode = 404;
        throw error;
    }

    // Verify current password
    const isPasswordValid = await bcrypt.compare(
        currentPassword,
        user.passwordHash
    );

    if (!isPasswordValid) {
        const error = new Error("Current password is incorrect");
        error.statusCode = 400;
        throw error;
    }

    if (currentPassword === newPassword) {
        const error = new Error(
            "New password must be different from current password"
        );
        error.statusCode = 400;
        throw error;
    }

    // Hash new password
    const newPasswordHash = await bcrypt.hash(newPassword, 10);

    await prisma.user.update({
        where: { id: userId },
        data: {
            passwordHash: newPasswordHash
        }
    });

    return {
        message: "Password changed successfully"
    };
};

