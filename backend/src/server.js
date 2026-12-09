
import app from "./app.js";
import env from "./config/env.js";

// Start the Express server
const server = app.listen(env.PORT, () => {
    console.log(`Server connected successfully on port ${env.PORT}`);
});

// Handle unexpected server errors
server.on("error", (error) => {
    console.error("Server startup error:", error);
    process.exit(1);
});
