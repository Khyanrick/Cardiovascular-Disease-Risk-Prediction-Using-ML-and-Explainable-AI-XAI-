import express from "express";

import { authenticate } from "../middleware/authenticate.js";
import { authorize } from "../middleware/authorize.js";

import {
    getProfile,
    updateProfile,
    getAllUsers,
    getUserById,
    deleteOwnAccount,
    changePassword
} from "../modules/users/user.controller.js";

const userRouter = express.Router();

// Authenticated user routes
userRouter.get("/profile", authenticate, getProfile);
userRouter.patch("/profile", authenticate, updateProfile);
userRouter.delete("/account", authenticate, deleteOwnAccount);

// Admin-only routes
userRouter.get(
    "/admin/users",
    authenticate,
    authorize("ADMIN"),
    getAllUsers
);

userRouter.get(
    "/admin/users/:id",
    authenticate,
    authorize("ADMIN"),
    getUserById
);

//change password
userRouter.patch(
    "/profile/password",
    authenticate,
    changePassword
);

export default userRouter;