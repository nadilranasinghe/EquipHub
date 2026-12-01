const app = require("./app");

const PORT = process.env.PORT || 3000;

// Start the Express server
app.listen(PORT, () => {
    console.log(`EquipHub API running on port ${PORT}`);
    console.log(`http://localhost:${PORT}`);
});