require("dotenv").config();

const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const rateLimit = require("express-rate-limit");

const app = express();

// Security middleware
app.use(helmet());

// Allow requests from the React front end
app.use(cors({
    origin: process.env.CLIENT_URL || "http://localhost:5173",
    credentials: true
}));

// Limit excessive API requests
const limiter = rateLimit({
    windowMs: 15 * 60 * 1000,
    limit: 200,
    message: {
        error: "Too many requests. Please try again later."
    }
});

app.use("/api", limiter);

// Parse incoming JSON requests
app.use(express.json());

// Welcome endpoint
app.get("/", (req, res) => {
    res.status(200).json({
        message: "Welcome to EquipHub API"
    });
});

// Health check endpoint
app.get("/api/health", (req, res) => {
    res.status(200).json({
        status: "OK",
        service: "EquipHub API"
    });
});

// Handle unknown endpoints
app.use((req, res) => {
    res.status(404).json({
        error: "Endpoint not found"
    });
});

// Global error handler
app.use((err, req, res, next) => {
    const status = err.status || 500;

    res.status(status).json({
        error: status === 400
            ? "Invalid request"
            : "Request could not be processed"
    });
});

module.exports = app;