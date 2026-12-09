
// Automatically update the copyright year
document.getElementById("year").textContent =
    new Date().getFullYear();


const API_URL = "https://3p5ymzpl0b.execute-api.ap-south-1.amazonaws.com/prod/count";

async function updateVisitorCount() {
    const counterElement = document.getElementById("visitor-count");

    if (!counterElement) return;

    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Failed to fetch visitor count");
        }

        const data = await response.json();

        counterElement.textContent = data.visitorCount;

    } catch (error) {
        console.error("Visitor counter error:", error);
        counterElement.textContent = "Unavailable";
    }
}

updateVisitorCount();
