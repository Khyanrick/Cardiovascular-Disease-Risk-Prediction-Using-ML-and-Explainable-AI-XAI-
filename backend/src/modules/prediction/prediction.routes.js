
import express from "express";

import { authenticate } from "../../middleware/authenticate.js";
import { validateRequest } from "../../middleware/validateRequest.js";

import {
    predictionSchema
} from "./prediction.validation.js";

import {
    createPredictionController,
    predictionHistoryController,
    predictionDetailsController
} from "./prediction.controller.js";

const router = express.Router();

//history and data from user library
router.get("/history", authenticate, predictionHistoryController);

router.get("/:id", authenticate, predictionDetailsController);


// Authentication → Validation → Controller
router.post(
    "/",
    authenticate,
    validateRequest(predictionSchema),
    createPredictionController
);

export default router;
