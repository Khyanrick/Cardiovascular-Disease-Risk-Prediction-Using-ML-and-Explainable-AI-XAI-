
import * as userService from "./user.service.js";

// Get currently authenticated user's profile
export const getProfile = async (req, res, next) => {
    try {
        const user = await userService.getUserProfile(req.user.id);

        return res.status(200).json({
            success: true,
            message: "Profile retrieved successfully",
            data: user
        });
    } catch (error) {
        next(error);
    }
};


// Update currently authenticated user's profile
export const updateProfile = async (req, res, next) => {
    try {
        const updatedUser = await userService.updateUserProfile(
            req.user.id,
            req.body
        );

        return res.status(200).json({
            success: true,
            message: "Profile updated successfully",
            data: updatedUser
        });
    } catch (error) {
        next(error);
    }
};


// Get all registered users (Admin only)
export const getAllUsers = async (req, res, next) => {
    try {
        const users = await userService.getAllUsers();

        return res.status(200).json({
            success: true,
            message: "Users retrieved successfully",
            data: users
        });
    } catch (error) {
        next(error);
    }
};


// Get a specific user by ID (Admin only)
export const getUserById = async (req, res, next) => {
    try {
        const userId = Number(req.params.id);

        if (!Number.isSafeInteger(userId) || userId <= 0) {
            const error = new Error("Invalid user ID");
            error.statusCode = 400;
            throw error;
        }

        const user = await userService.getUserById(userId);

        return res.status(200).json({
            success: true,
            message: "User retrieved successfully",
            data: user
        });
    } catch (error) {
        next(error);
    }
};

// Delete currently authenticated user's account
export const deleteOwnAccount = async (req, res, next) => {
    try {
        const deletedUser = await userService.deleteUserAccount(
            req.user.id
        );

        return res.status(200).json({
            success: true,
            message: "Account deleted successfully",
            data: deletedUser
        });
    } catch (error) {
        next(error);
    }
};


export const changePassword = async (req, res, next) => {
    try {
        const { currentPassword, newPassword } = req.body;

        if (
            typeof currentPassword !== "string" ||
            typeof newPassword !== "string" ||
            !currentPassword ||
            newPassword.length < 8
        ) {
            return res.status(400).json({
                success: false,
                message: "Provide your current password and a new password of at least 8 characters"
            });
        }

        const result = await userService.changeUserPassword(
            req.user.id,
            currentPassword,
            newPassword
        );

        return res.status(200).json({
            success: true,
            message: result.message
        });
    } catch (error) {
        next(error);
    }
};
