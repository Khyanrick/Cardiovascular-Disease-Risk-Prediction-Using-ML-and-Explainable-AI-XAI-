
import {
    loginUser,
    registerUser
} from "./auth.service.js";

export const loginController = async (req, res, next) => {
try {
    const result = await loginUser(req.body); //first define the req part... send to LoginUser to auth

    return res.status(200).json({              //res is defined later with appropriate port
        success : true,
        message : "login successfull",
        data: result
    });
}catch (error){
    next(error);
}
};

export const registerController = async (req, res, next) => {
    try {
        const result = await registerUser (req.body);
        
        return res.status(201).json ({
            success : true,
            message : "registration successfull",
            data : result
        });
    }catch (error){
        next(error);
    }
}