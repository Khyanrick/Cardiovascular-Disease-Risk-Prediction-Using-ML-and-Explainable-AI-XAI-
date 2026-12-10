# Environment Configuration (`env.js`)

## 1. Purpose

The environment configuration module centralizes all application configuration variables.

It is responsible for:

- Loading environment variables from the `.env` file.
- Validating configuration values using Zod.
- Preventing application startup when required configuration is invalid.
- Exporting a centralized configuration object for other backend modules.

This prevents configuration values from being scattered throughout the application.

## 2. Dependencies

| Package | Responsibility |
|---|---|
| `dotenv` | Loads `.env` variables into `process.env`. |
| `zod` | Validates environment variables against a defined schema. |

Installation:

```bash
npm install dotenv zod
```

## 3. Environment Variables

The `.env` file stores the application's configuration values.

Example:

```env
NODE_ENV=development
PORT=3000
DATABASE_URL=postgresql://username:password@localhost:5432/cvd
JWT_SECRET=your_long_random_secret
FRONTEND_URL=http://localhost:5173
```

### Configuration reference

| Variable | Purpose |
|---|---|
| `NODE_ENV` | Defines the application environment. |
| `PORT` | Defines the HTTP server listening port. |
| `DATABASE_URL` | PostgreSQL connection string. |
| `JWT_SECRET` | Secret used for JWT signing and verification. |
| `FRONTEND_URL` | Frontend origin used for CORS configuration. |

## 4. Schema Definition

Zod defines the validation rules for environment variables.

```js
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

    FRONTEND_URL: z.string().url()
});
```

### Important Zod methods

| Method | Function |
|---|---|
| `z.object()` | Defines an object schema. |
| `z.enum()` | Restricts a value to predefined options. |
| `z.string()` | Requires a string. |
| `z.coerce.number()` | Converts input into a number. |
| `.int()` | Requires an integer. |
| `.min()` | Defines a minimum value or length. |
| `.max()` | Defines a maximum value or length. |
| `.default()` | Provides a default value when input is missing. |
| `.url()` | Validates URL format. |

## 5. Environment Validation

```js
const parsedEnv = envSchema.safeParse(process.env);
```

`process.env` contains the environment variables available to the Node.js process.

`safeParse()` validates these variables against `envSchema`.

It returns:

- `success: true` with validated data if validation succeeds.
- `success: false` with error details if validation fails.

It also performs transformations such as converting the PORT string into a number.

## 6. Fail-Fast Startup Validation

```js
if (!parsedEnv.success) {
    console.error("Invalid environment configuration:");
    console.error(parsedEnv.error.flatten().fieldErrors);
    process.exit(1);
}
```

If validation fails:

1. The configuration errors are displayed.
2. The Node.js process terminates.
3. The application does not continue starting with invalid configuration.

This is known as **fail-fast behaviour**.

## 7. Centralized Configuration Export

After validation, the configuration is organized into a single object.

```js
export const config = {
    app: {
        environment: parsedEnv.data.NODE_ENV,
        port: parsedEnv.data.PORT
    },

    database: {
        url: parsedEnv.data.DATABASE_URL
    },

    auth: {
        jwtSecret: parsedEnv.data.JWT_SECRET
    },

    frontend: {
        url: parsedEnv.data.FRONTEND_URL
    }
};
```

### Configuration groups

| Group | Responsibility |
|---|---|
| `config.app` | Application environment and port. |
| `config.database` | Database connection configuration. |
| `config.auth` | Authentication configuration. |
| `config.frontend` | Frontend communication configuration. |

Other backend modules import `config` instead of directly accessing `process.env`.

Example:

```js
import { config } from "./config/env.js";

console.log(config.app.port);
```

## 8. Execution Flow

1. `dotenv` loads `.env` values into `process.env`.
2. Zod defines the configuration validation rules.
3. `safeParse()` validates the environment variables.
4. Invalid configuration terminates application startup.
5. Validated values are organized into the `config` object.
6. The configuration object is exported for use throughout the backend.

## 9. Security Considerations

- Never commit `.env` files containing actual credentials.
- Add `.env` to `.gitignore`.
- Keep a `.env.example` file containing placeholder values.
- Use cryptographically random JWT secrets.
- Avoid logging database credentials or authentication secrets.

## 10. Key Concepts

| Concept | Meaning |
|---|---|
| `.env` | File containing environment configuration. |
| `process.env` | Node.js interface for accessing environment variables. |
| `dotenv` | Loads `.env` file contents into `process.env`. |
| Zod schema | Defines configuration validation rules. |
| `safeParse()` | Validates data and returns a success/error result. |
| `config` | Centralized, validated configuration interface. |

**Design principle:** Configuration loading, validation, and consumption should be separated. Other application modules should depend on the centralized configuration interface rather than managing environment variables independently.