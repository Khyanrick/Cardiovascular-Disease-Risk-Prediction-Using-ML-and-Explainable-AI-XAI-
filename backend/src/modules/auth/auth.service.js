import bcrypt from "bcrypt";
import jwt from "jsonwebtoken";
import prisma  from "../../database/prisma.js";
import env from "../../config/env.js";


// Register user service
export const registerUser = async (Userdata) => {
    //export the details from user data
    const {email, password, name} = Userdata;

    //check if user already exist
    const existingUser = await prisma.user.findUnique({
        where : { email }
    });

    if (existingUser){
        //error throw code
        const error = new Error("email already registered");
        error.statusCode = 409;
        throw error;
    }

    //if new user hash the password and store it
    const hashPassword = await bcrypt.hash(password, 24);

    //create new user 
    const user = await prisma.user.create({
        data : {
            name,
            email,
            password : hashedPassword
        },
        select : {
            id : true, 
            name : true,
            email : true,
            role : true,
            createdAt: true
        }
    });
    return user;
};

// Login User function

export const loginUser = async (Userdata) => {
    const { email, password } = Userdata;

    //find user by email
    const user = await prisma.user.findUnique({
        where : { email }
    });

    if (!user){
        const error = new Error("Invalid email or password");
        error.statusCode = 401;
        throw error;
    }

    // Compare submitted password with stored pawword hash
    const passwordMatch = await bcrypt.compare(
        password,
        user.password
    );

    if (!passwordMatch) {
        const error = new Error("invalid email or password");
        error.statusCode = 401;
        throw error;
    }

    //if not then generate JWT
    const token = jwt.sign( 
        {
            userId: user.id,
            role: user.role
        },
        env.JWT_SECRET,
        {
            expiresIn: "1d"
        });
        return {
             user: {
            id: user.id,
            name: user.name,
            email: user.email,
            role: user.role
        },
        token
    };
};
