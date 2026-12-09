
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
