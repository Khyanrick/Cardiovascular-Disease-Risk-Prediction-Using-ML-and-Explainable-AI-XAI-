## npm install express

File	    Responsibility
app.js	    Configure Express, middleware and API routes
server.js	Start the HTTP server and listen on a port

## test content for app.js:

import express from "express";

//creating a new express instense
const app = express();

//Middleware to parse incomming JSON

app.use(express.json());

//First Api Endpoint

app.get("/api/health", (req, res) =>{
    res.status(200).json({
        status: "success",
        message: "Backend is running" 
    });
});

export default app;

## then set up server.js

import app from "./app.js";
import { config } from "./config/env.js";

const server = app.listen(config.app.port, () => {
    console.log(`Server running on port ${config.app.port}`); //``backticks are used
});


import app from "./app.js" //default export
import { config }  from  "./config/env.js" //named export need { }

## npm run dev
for the initial running of dev script..
it may be first needed to be added under the scripts {}section of the package.json


# Testing the server
After the server runs 
open up a terminal and run:  curl http://localhost:3000/api/health

it should output success