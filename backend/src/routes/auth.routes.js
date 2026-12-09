import express from "express" ;
import { registerController, loginController } from "../modules/auth/auth.controller";


const auth_router = express.Router();

auth_router.post("/login",loginController);

auth_router.post("/register", registerController);

export default auth_router;
