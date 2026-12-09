-- CreateEnum
CREATE TYPE "UserRole" AS ENUM ('USER', 'ADMIN');

-- CreateEnum
CREATE TYPE "ExplanationMethod" AS ENUM ('SHAP', 'LIME');

-- CreateTable
CREATE TABLE "users" (
    "id" SERIAL NOT NULL,
    "name" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "passwordHash" TEXT NOT NULL,
    "role" "UserRole" NOT NULL DEFAULT 'USER',
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "users_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "predictions" (
    "id" SERIAL NOT NULL,
    "userId" INTEGER NOT NULL,
    "riskLevel" TEXT NOT NULL,
    "probability" DOUBLE PRECISION NOT NULL,
    "modelVersion" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "predictions_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "prediction_inputs" (
    "id" SERIAL NOT NULL,
    "predictionId" INTEGER NOT NULL,
    "inputData" JSONB NOT NULL,

    CONSTRAINT "prediction_inputs_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "prediction_explanations" (
    "id" SERIAL NOT NULL,
    "predictionId" INTEGER NOT NULL,
    "method" "ExplanationMethod" NOT NULL,
    "explanationData" JSONB NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "prediction_explanations_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "users_email_key" ON "users"("email");

-- CreateIndex
CREATE INDEX "predictions_userId_createdAt_idx" ON "predictions"("userId", "createdAt");

-- CreateIndex
CREATE UNIQUE INDEX "prediction_inputs_predictionId_key" ON "prediction_inputs"("predictionId");

-- CreateIndex
CREATE UNIQUE INDEX "prediction_explanations_predictionId_method_key" ON "prediction_explanations"("predictionId", "method");

-- AddForeignKey
ALTER TABLE "predictions" ADD CONSTRAINT "predictions_userId_fkey" FOREIGN KEY ("userId") REFERENCES "users"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "prediction_inputs" ADD CONSTRAINT "prediction_inputs_predictionId_fkey" FOREIGN KEY ("predictionId") REFERENCES "predictions"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "prediction_explanations" ADD CONSTRAINT "prediction_explanations_predictionId_fkey" FOREIGN KEY ("predictionId") REFERENCES "predictions"("id") ON DELETE CASCADE ON UPDATE CASCADE;
