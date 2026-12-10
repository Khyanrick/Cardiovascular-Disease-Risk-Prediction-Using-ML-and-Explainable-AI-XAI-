import prisma from "../../database/prisma.js";
import env from "../../config/env.js";

// ==========================================
// ML SERVICE COMMUNICATION
// ==========================================

const callMLService = async (endpoint, inputData) => {
    let response;

    try {
        response = await fetch(
            `${env.ML_SERVICE_URL}${endpoint}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(inputData),
                signal: AbortSignal.timeout(30000)
            }
        );
    } catch (error) {
        const serviceError = new Error(
            `ML service unavailable at ${endpoint}`
        );

        serviceError.statusCode = 503;
        throw serviceError;
    }

    if (!response.ok) {
        const serviceError = new Error(
            `ML service failed at ${endpoint}`
        );

        serviceError.statusCode =
            response.status === 422 ? 502 : 503;

        throw serviceError;
    }

    let result;

    try {
        result = await response.json();
    } catch {
        const error = new Error(
            "Invalid JSON response from ML service"
        );

        error.statusCode = 502;
        throw error;
    }

    if (result?.success !== true || !result?.data) {
        const error = new Error(
            `Invalid response from ML service at ${endpoint}`
        );

        error.statusCode = 502;
        throw error;
    }

    return result.data;
};


// ==========================================
// PREDICTION VALIDATION
// ==========================================

const validatePrediction = (prediction) => {

    if (
        typeof prediction?.probability !== "number" ||
        !Number.isFinite(prediction.probability) ||
        prediction.probability < 0 ||
        prediction.probability > 1 ||

        !["HIGH", "LOW"].includes(prediction.riskLevel) ||

        typeof prediction.threshold !== "number" ||
        !Number.isFinite(prediction.threshold) ||
        prediction.threshold < 0 ||
        prediction.threshold > 1 ||

        typeof prediction.prediction !== "number" ||
        ![0, 1].includes(prediction.prediction) ||

        typeof prediction.modelVersion !== "string"
    ) {
        const error = new Error(
            "ML service returned an invalid prediction"
        );

        error.statusCode = 502;
        throw error;
    }

    if (
        prediction.riskLevel !==
        (prediction.prediction === 1 ? "HIGH" : "LOW")
    ) {
        const error = new Error(
            "ML prediction classification is inconsistent"
        );

        error.statusCode = 502;
        throw error;
    }
};


// ==========================================
// EXPLANATION VALIDATION
// ==========================================

const validateExplanation = (explanation) => {

    if (
        !explanation?.shap ||
        !Array.isArray(explanation.shap.explanations) ||

        !explanation?.lime ||
        !Array.isArray(explanation.lime.explanations)
    ) {
        const error = new Error(
            "ML service returned invalid explanations"
        );

        error.statusCode = 502;
        throw error;
    }
};


// ==========================================
// CREATE PREDICTION
// ==========================================

export const createPrediction = async (userId, inputData) => {

    // 1. Request prediction and explanation concurrently

    const [mlResult, explanationResult] = await Promise.all([

        callMLService("/predict", inputData),

        callMLService("/explain", inputData)

    ]);

    // 2. Validate both responses

    validatePrediction(mlResult);

    validateExplanation(explanationResult);

    // 3. Save prediction, inputs and explanations atomically

    const savedPrediction = await prisma.prediction.create({

        data: {
            userId,

            probability: mlResult.probability,

            riskLevel: mlResult.riskLevel,

            modelVersion: mlResult.modelVersion,

            input: {
                create: {
                    inputData
                }
            },

            explanations: {
                create: [
                    {
                        method: "SHAP",
                        explanationData: explanationResult.shap
                    },
                    {
                        method: "LIME",
                        explanationData: explanationResult.lime
                    }
                ]
            }
        },

        select: {
            id: true,
            probability: true,
            riskLevel: true,
            modelVersion: true,
            createdAt: true,

            input: {
                select: {
                    inputData: true
                }
            },

            explanations: {
                select: {
                    id: true,
                    method: true,
                    explanationData: true,
                    createdAt: true
                }
            }
        }
    });

    // 4. Return stored result

    return {
        ...savedPrediction,

        riskPercentage: Number(
            (savedPrediction.probability * 100).toFixed(2)
        ),

        threshold: mlResult.threshold,

        prediction: mlResult.prediction
    };
};


// ==========================================
// PREDICTION HISTORY
// ==========================================

export const getPredictionHistory = async (
    userId,
    page = 1,
    limit = 10
) => {

    const skip = (page - 1) * limit;

    const [predictions, total] = await Promise.all([

        prisma.prediction.findMany({
            where: { userId },
            orderBy: { createdAt: "desc" },
            skip,
            take: limit,

            select: {
                id: true,
                probability: true,
                riskLevel: true,
                modelVersion: true,
                createdAt: true
            }
        }),

        prisma.prediction.count({
            where: { userId }
        })

    ]);

    return {
        predictions: predictions.map((prediction) => ({
            ...prediction,

            riskPercentage: Number(
                (prediction.probability * 100).toFixed(2)
            )
        })),

        pagination: {
            page,
            limit,
            total,
            totalPages: Math.ceil(total / limit)
        }
    };
};


// ==========================================
// GET PREDICTION DETAILS
// ==========================================

export const getPredictionById = async (
    userId,
    predictionId
) => {

    const prediction = await prisma.prediction.findFirst({

        where: {
            id: predictionId,
            userId
        },

        include: {
            input: true,
            explanations: true
        }

    });

    if (!prediction) {
        const error = new Error("Prediction not found");
        error.statusCode = 404;
        throw error;
    }

    return {
        ...prediction,

        riskPercentage: Number(
            (prediction.probability * 100).toFixed(2)
        )
    };
};