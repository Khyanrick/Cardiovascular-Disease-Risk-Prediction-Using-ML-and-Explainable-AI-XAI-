
import "dotenv/config";
import { z } from "zod";

// 1. Define environment variable schema
const envSchema = z.object({
    NODE_ENV: z.enum(["development", "production", "test"])
    .default("development"),
    
    PORT: z.coerce.number()
    .int()
    .min(1)
    .max(65535)
    .default(3000),
    
    DATABASE_URL: z.string().min(1),
    
    JWT_SECRET: z.string().min(32),
    
    FRONTEND_URL: z.string().url(),

    ML_SERVICE_URL: z.string().url()
    .default("http://127.0.0.1:8000")
});

// 2. Validate environment variables
const parsedEnv = envSchema.safeParse(process.env);

// 3. Handle validation errors
if (!parsedEnv.success) {
    console.error("Invalid environment configuration:");
    console.error(parsedEnv.error.flatten().fieldErrors);
    process.exit(1);
}

// 4. Export centralized configuration
const env = {
    ML_SERVICE_URL: parsedEnv.data.ML_SERVICE_URL,
    NODE_ENV: parsedEnv.data.NODE_ENV,
    PORT: parsedEnv.data.PORT,
    DATABASE_URL: parsedEnv.data.DATABASE_URL,
    JWT_SECRET: parsedEnv.data.JWT_SECRET,
    FRONTEND_URL: parsedEnv.data.FRONTEND_URL
};

export default env;
