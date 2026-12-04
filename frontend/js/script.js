// Get HTML elements
const taskFilter = document.getElementById("taskFilter");
const taskList = document.getElementById("taskList");

// Get modal elements
const createTaskButton = document.getElementById("createTaskButton");
const createTaskModal = document.getElementById("createTaskModal");
const closeTaskModal = document.getElementById("closeTaskModal");
const cancelTaskButton = document.getElementById("cancelTaskButton");
const createTaskForm = document.getElementById("createTaskForm");


// Apply the selected filter
function applyTaskFilter() {

    const selectedStatus = taskFilter.value;

    const taskItems = taskList.querySelectorAll(".task-item");

    taskItems.forEach(function (task) {

        const taskStatus = task.dataset.status;

        if (
            selectedStatus === "all" ||
            selectedStatus === taskStatus
        ) {
            task.style.display = "flex";
        } else {
            task.style.display = "none";
        }

    });
}


// Listen for changes in the filter
taskFilter.addEventListener("change", applyTaskFilter);


// Update dashboard statistics
function updateDashboard() {

    const taskItems = taskList.querySelectorAll(".task-item");

    const total = taskItems.length;

    const completed = taskList.querySelectorAll(
        '.task-item[data-status="completed"]'
    ).length;

    const pending = taskList.querySelectorAll(
        '.task-item[data-status="pending"]'
    ).length;

    const productivity = total > 0
        ? Math.round((completed / total) * 100)
        : 0;

    document.getElementById("totalTasks").textContent = total;
    document.getElementById("pendingTasks").textContent = pending;
    document.getElementById("completedTasks").textContent = completed;
    document.getElementById("productivity").textContent =
        `${productivity}%`;
}


// Handle checkbox clicks using event delegation
taskList.addEventListener("click", function (event) {

    const checkbox = event.target.closest(".task-checkbox");

    if (!checkbox || !taskList.contains(checkbox)) {
        return;
    }

    const task = checkbox.closest(".task-item");

    const isCompleted = task.dataset.status === "completed";

    const newStatus = isCompleted ? "pending" : "completed";

    task.dataset.status = newStatus;

    checkbox.classList.toggle("checked", newStatus === "completed");

    checkbox.textContent =
        newStatus === "completed" ? "✓" : "";

    checkbox.setAttribute(
        "aria-label",
        newStatus === "completed"
            ? "Mark task as pending"
            : "Mark task as completed"
    );

    const statusLabel = task.querySelector(".status");

    statusLabel.classList.remove("pending", "completed");
    statusLabel.classList.add(newStatus);

    statusLabel.textContent =
        newStatus === "completed" ? "Completed" : "Pending";

    updateDashboard();
    applyTaskFilter();

});


// Open modal
createTaskButton.addEventListener("click", function () {
    createTaskModal.showModal();
});


// Close modal using X button
closeTaskModal.addEventListener("click", function () {
    createTaskModal.close();
    createTaskForm.reset();
});


// Close modal using Cancel button
cancelTaskButton.addEventListener("click", function () {
    createTaskModal.close();
    createTaskForm.reset();
});


// Create a new task element
function createTaskElement(title, description) {

    const task = document.createElement("article");
    task.classList.add("task-item");
    task.dataset.status = "pending";

    const checkbox = document.createElement("button");
    checkbox.type = "button";
    checkbox.classList.add("task-checkbox");
    checkbox.setAttribute("aria-label", "Mark task as completed");

    const taskInfo = document.createElement("div");
    taskInfo.classList.add("task-info");

    const taskTitle = document.createElement("h3");
    taskTitle.textContent = title;

    const taskDescription = document.createElement("p");
    taskDescription.textContent = description || "No description provided.";

    const status = document.createElement("span");
    status.classList.add("status", "pending");
    status.textContent = "Pending";

    taskInfo.appendChild(taskTitle);
    taskInfo.appendChild(taskDescription);

    task.appendChild(checkbox);
    task.appendChild(taskInfo);
    task.appendChild(status);

    return task;
}


// Handle task form submission
createTaskForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const formData = new FormData(createTaskForm);

    const title = formData.get("title").trim();
    const description = formData.get("description").trim();

    if (!title) {
        return;
    }

    const newTask = createTaskElement(title, description);

    taskList.appendChild(newTask);

    createTaskForm.reset();
    createTaskModal.close();

    updateDashboard();
    applyTaskFilter();

});


// Initialize dashboard
updateDashboard();
applyTaskFilter();

// Check API connection
async function checkAPIConnection() {

    try {

        const response = await fetch("http://localhost:8000/health");

        const data = await response.json();

        console.log("API Response:", data);

    } catch (error) {

        console.error("API connection failed:", error);

    }

}

// Execute API connection check
checkAPIConnection();