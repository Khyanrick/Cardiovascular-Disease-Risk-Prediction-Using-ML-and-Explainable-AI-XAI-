
import {
    getPredictionHistory,
    getPredictionById,
    createPrediction
} from "./prediction.service.js";

export const predictionHistoryController = async (req, res, next) => {
    try {
        const page = Number(req.query.page ?? 1);
        const limit = Number(req.query.limit ?? 10);

        if (
            !Number.isInteger(page) || page < 1 ||
            !Number.isInteger(limit) || limit < 1 || limit > 50
        ) {
            return res.status(400).json({
                success: false,
                message: "Invalid pagination parameters"
            });
        }

        const result = await getPredictionHistory(
            req.user.id,
            page,
            limit
        );

        return res.status(200).json({
            success: true,
            data: result
        });
    } catch (error) {
        next(error);
    }
};


export const predictionDetailsController = async (req, res, next) => {
    try {
        const predictionId = Number(req.params.id);

        if (!Number.isSafeInteger(predictionId) || predictionId < 1) {
            return res.status(400).json({
                success: false,
                message: "Invalid prediction ID"
            });
        }

        const result = await getPredictionById(
            req.user.id,
            predictionId
        );

        return res.status(200).json({
            success: true,
            data: result
        });
    } catch (error) {
        next(error);
    }
};


export const createPredictionController = async (req, res, next) => {
    try {
        const result = await createPrediction(
            req.user.id,
            req.validatedBody
        );

        return res.status(201).json({
            success: true,
            message: "Prediction generated successfully",
            data: result
        });

    } catch (error) {
        return next(error);
    }
};
