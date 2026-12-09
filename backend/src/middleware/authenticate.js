import jwt from "jsonwebtoken";

export const authenticate =  (req, res, next) => {
    try {
        const authHeader = req.headers.authorization;

        //check if the authorization header exists
        if (!authHeader || !authHeader.startsWith("bearer ")){
            return res.status(401).json({
                success: false,
                message: "Authentication token required"
            });
        }
        //extract the bearer token
        const token = authHeader.split(" ")[1];

        //verify token
        const decoded = jwt.verify(
            token,
            process.env.JWT_SECRET
        );

        //attach the authenticate user to request
        req.user = {
            id : decoded.userId,
            role : decoded.role
        };

        next();

    }catch (error){
         return res.status(401).json({
            success: false,
            message: "Invalid or expired authentication token"
        });
    }

}