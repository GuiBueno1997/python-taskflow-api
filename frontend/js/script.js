// Get HTML elements
const taskFilter = document.getElementById("taskFilter");
const taskList = document.getElementById("taskList");

// Login elements
const loginModal = document.getElementById("loginModal");
const loginForm = document.getElementById("loginForm");
const loginError = document.getElementById("loginError");

// Authentication
let accessToken = null;

// Authenticate user
async function login(username, password) {
  loginError.textContent = "";

  try {
    const formData = new URLSearchParams();

    formData.append("username", username);
    formData.append("password", password);

    const response = await fetch("http://localhost:8000/token", {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error("Invalid username or password.");
    }

    accessToken = data.access_token;

    loginModal.close();

    console.log("Login successful!");

    // Load authenticated user's tasks
    await loadTasks();
  } catch (error) {
    loginError.textContent = error.message;
  }
}

// Handle login form submission
loginForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const username = loginForm.elements.username.value.trim();
  const password = loginForm.elements.password.value;

  await login(username, password);
});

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

    if (selectedStatus === "all" || selectedStatus === taskStatus) {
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
    '.task-item[data-status="completed"]',
  ).length;

  const pending = taskList.querySelectorAll(
    '.task-item[data-status="pending"]',
  ).length;

  const productivity = total > 0 ? Math.round((completed / total) * 100) : 0;

  document.getElementById("totalTasks").textContent = total;
  document.getElementById("pendingTasks").textContent = pending;
  document.getElementById("completedTasks").textContent = completed;
  document.getElementById("productivity").textContent = `${productivity}%`;
}

// Handle checkbox clicks using event delegation
taskList.addEventListener("click", async function (event) {
  // Handle task deletion
  const deleteButton = event.target.closest(".task-delete-button");

  if (deleteButton && taskList.contains(deleteButton)) {
    const task = deleteButton.closest(".task-item");
    const taskId = task.dataset.id;

    const confirmed = confirm("Are you sure you want to delete this task?");

    if (!confirmed) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/tasks/${taskId}`, {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });

      if (!response.ok) {
        throw new Error("Failed to delete task.");
      }

      task.remove();

      updateDashboard();
      applyTaskFilter();

      console.log("Task deleted successfully!");
    } catch (error) {
      console.error("Error deleting task:", error);
      alert(error.message);
    }

    return;
  }

  const checkbox = event.target.closest(".task-checkbox");

  if (!checkbox || !taskList.contains(checkbox)) {
    return;
  }

  const task = checkbox.closest(".task-item");

  const taskId = task.dataset.id;

  const isCompleted = task.dataset.status === "completed";

  const newCompletedStatus = !isCompleted;

  try {
    const response = await fetch(`http://localhost:8000/tasks/${taskId}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify({
        completed: newCompletedStatus,
      }),
    });

    if (!response.ok) {
      throw new Error("Failed to update task status.");
    }

    const newStatus = newCompletedStatus ? "completed" : "pending";

    task.dataset.status = newStatus;

    checkbox.classList.toggle("checked", newCompletedStatus);

    checkbox.textContent = newCompletedStatus ? "✓" : "";

    checkbox.setAttribute(
      "aria-label",
      newCompletedStatus ? "Mark task as pending" : "Mark task as completed",
    );

    const statusLabel = task.querySelector(".status");

    statusLabel.classList.remove("pending", "completed");
    statusLabel.classList.add(newStatus);

    statusLabel.textContent = newCompletedStatus ? "Completed" : "Pending";

    updateDashboard();
    applyTaskFilter();

    console.log("Task status updated successfully!");
  } catch (error) {
    console.error("Error updating task:", error);
    alert(error.message);
  }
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

// Create a task element from API data
function createTaskElement(taskData) {
  const task = document.createElement("article");
  task.classList.add("task-item");

  // Store API task ID and status
  task.dataset.id = taskData.id;

  const statusValue = taskData.completed ? "completed" : "pending";

  task.dataset.status = statusValue;

  const checkbox = document.createElement("button");
  checkbox.type = "button";
  checkbox.classList.add("task-checkbox");

  if (taskData.completed) {
    checkbox.classList.add("checked");
    checkbox.textContent = "✓";
  }

  checkbox.setAttribute(
    "aria-label",
    taskData.completed ? "Mark task as pending" : "Mark task as completed",
  );

  const taskInfo = document.createElement("div");
  taskInfo.classList.add("task-info");

  const taskTitle = document.createElement("h3");
  taskTitle.textContent = taskData.title;

  const taskDescription = document.createElement("p");
  taskDescription.textContent =
    taskData.description || "No description provided.";

  const status = document.createElement("span");
  status.classList.add("status", statusValue);

  status.textContent = taskData.completed ? "Completed" : "Pending";

  taskInfo.appendChild(taskTitle);
  taskInfo.appendChild(taskDescription);

  // Create delete button
  const deleteButton = document.createElement("button");

  deleteButton.type = "button";
  deleteButton.classList.add("task-delete-button");
  deleteButton.textContent = "Delete";

  deleteButton.setAttribute("aria-label", `Delete task: ${taskData.title}`);

  task.appendChild(checkbox);
  task.appendChild(taskInfo);
  task.appendChild(status);
  task.appendChild(deleteButton);

  return task;
}

// Load tasks from API
async function loadTasks() {
  try {
    const response = await fetch("http://localhost:8000/tasks", {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    });

    if (!response.ok) {
      throw new Error("Failed to load tasks.");
    }

    const tasks = await response.json();

    // Remove existing HTML tasks
    taskList.innerHTML = "";

    // Create an HTML element for each API task
    tasks.forEach(function (taskData) {
      const taskElement = createTaskElement(taskData);

      taskList.appendChild(taskElement);
    });

    updateDashboard();
    applyTaskFilter();

    console.log("Tasks loaded successfully!");
  } catch (error) {
    console.error("Error loading tasks:", error);
  }
}

// Handle task form submission
createTaskForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const formData = new FormData(createTaskForm);

  const title = formData.get("title").trim();
  const description = formData.get("description").trim();

  if (!title) {
    return;
  }

  try {
    const response = await fetch("http://localhost:8000/tasks", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify({
        title: title,
        description: description || null,
      }),
    });

    const taskData = await response.json();

    if (!response.ok) {
      throw new Error(taskData.detail || "Failed to create task.");
    }

    const newTask = createTaskElement(taskData);

    taskList.appendChild(newTask);

    createTaskForm.reset();
    createTaskModal.close();

    updateDashboard();
    applyTaskFilter();

    console.log("Task created successfully!");
  } catch (error) {
    console.error("Error creating task:", error);
    alert(error.message);
  }
});

// Initialize dashboard
updateDashboard();
applyTaskFilter();

// Require authentication on page load
loginModal.showModal();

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
