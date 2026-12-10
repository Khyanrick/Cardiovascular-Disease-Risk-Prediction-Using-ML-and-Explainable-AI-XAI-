
import { z } from "zod";

export const predictionSchema = z.object({
    age: z.number().int().min(1).max(120),

    sex: z.number().int().min(0).max(1),

    cp: z.number().int().min(1).max(4),

    trestbps: z.number().int().min(50).max(250),

    chol: z.number().int().min(50).max(600),

    fbs: z.number().int().min(0).max(1),

    restecg: z.number().int().min(0).max(2),

    thalach: z.number().int().min(50).max(250),

    exang: z.number().int().min(0).max(1),

    oldpeak: z.number().min(0).max(10),

    slope: z.number().int().min(1).max(3),

    ca: z.number().int().min(0).max(3),

    thal: z.number().int().refine(
        value => [3, 6, 7].includes(value),
        { message: "Thal must be 3, 6, or 7" }
    )
}).strict();
