// Get HTML elements
const taskFilter = document.getElementById("taskFilter");
const taskList = document.getElementById("taskList");

// Login elements
const loginModal = document.getElementById("loginModal");
const loginForm = document.getElementById("loginForm");
const loginError = document.getElementById("loginError");

// Register elements
const registerModal = document.getElementById("registerModal");
const registerForm = document.getElementById("registerForm");
const registerError = document.getElementById("registerError");

const showRegisterButton = document.getElementById("showRegisterButton");
const backToLoginButton = document.getElementById("backToLoginButton");
// Open register modal
showRegisterButton.addEventListener("click", function () {
  loginModal.close();
  registerError.textContent = "";
  registerModal.showModal();
});

// Return to login modal
backToLoginButton.addEventListener("click", function () {
  registerModal.close();
  registerForm.reset();
  registerError.textContent = "";
  loginModal.showModal();
});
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
// Register new user
registerForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const username = registerForm.elements.username.value.trim();
  const password = registerForm.elements.password.value;
  const confirmPassword = registerForm.elements.confirmPassword.value;

  registerError.textContent = "";

  // Validate password confirmation
  if (password !== confirmPassword) {
    registerError.textContent = "Passwords do not match.";
    return;
  }

  try {
    const response = await fetch("http://localhost:8000/register", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        username: username,
        password: password,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Failed to create account.");
    }

    // Return to login after successful registration
    registerForm.reset();
    registerModal.close();
    loginModal.showModal();

    loginForm.elements.username.value = username;
    loginError.textContent = "Account created successfully. Please log in.";
  } catch (error) {
    registerError.textContent = error.message;
  }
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
  const deleteSubtaskButton = event.target.closest(".subtask-delete");

  // Handle subtask deletion
  if (deleteSubtaskButton && taskList.contains(deleteSubtaskButton)) {
    const task = deleteSubtaskButton.closest(".task-item");
    const taskId = task.dataset.id;
    const subtaskId = deleteSubtaskButton.dataset.id;

    const confirmed = confirm("Are you sure you want to delete this subtask?");

    if (!confirmed) return;

    deleteSubtaskButton.disabled = true;

    try {
      const response = await fetch(
        `http://localhost:8000/tasks/${taskId}/subtasks/${subtaskId}`,
        {
          method: "DELETE",
          headers: {
            Authorization: `Bearer ${accessToken}`,
          },
        },
      );

      if (!response.ok) {
        throw new Error("Failed to delete subtask.");
      }

      deleteSubtaskButton.closest(".subtask-item").remove();

      console.log("Subtask deleted successfully!");
    } catch (error) {
      console.error("Error deleting subtask:", error);
      alert(error.message);
      deleteSubtaskButton.disabled = false;
    }

    return;
  }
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
  // Handle subtasks toggle
  const subtasksButton = event.target.closest(".task-subtasks-toggle");

  if (subtasksButton && taskList.contains(subtasksButton)) {
    const task = subtasksButton.closest(".task-item");
    const taskId = task.dataset.id;

    const subtasksList = task.querySelector(".subtask-list");

    // Expand or collapse subtasks
    subtasksList.hidden = !subtasksList.hidden;

    // Load subtasks only once
    if (!subtasksList.hidden && !subtasksList.dataset.loaded) {
      try {
        const response = await fetch(
          `http://localhost:8000/tasks/${taskId}/subtasks`,
          {
            headers: {
              Authorization: `Bearer ${accessToken}`,
            },
          },
        );

        if (!response.ok) {
          throw new Error("Failed to load subtasks.");
        }

        const subtasks = await response.json();

        if (subtasks.length === 0) {
          const emptyMessage = document.createElement("p");

          emptyMessage.classList.add("subtask-empty-message");
          emptyMessage.textContent = "No subtasks yet.";

          subtasksList.appendChild(emptyMessage);
        } else {
          const list = document.createElement("ul");

          subtasks.forEach(function (subtaskData) {
            const item = createSubtaskElement(subtaskData);

            list.appendChild(item);
          });

          subtasksList.appendChild(list);
        }
        // Create subtask form
        const subtaskForm = document.createElement("form");
        subtaskForm.classList.add("subtask-form");

        const subtaskInput = document.createElement("input");
        subtaskInput.type = "text";
        subtaskInput.name = "title";
        subtaskInput.placeholder = "Enter a subtask...";
        subtaskInput.required = true;

        const addSubtaskButton = document.createElement("button");
        addSubtaskButton.type = "submit";
        addSubtaskButton.textContent = "Add";

        subtaskForm.appendChild(subtaskInput);
        subtaskForm.appendChild(addSubtaskButton);

        subtasksList.appendChild(subtaskForm);
        subtasksList.dataset.loaded = "true";

        console.log("Subtasks loaded successfully!");
      } catch (error) {
        console.error("Error loading subtasks:", error);
        subtasksList.textContent = "Failed to load subtasks.";
      }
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

    checkbox.textContent = "";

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
// Handle subtask form submission
taskList.addEventListener("submit", async function (event) {
  const subtaskForm = event.target.closest(".subtask-form");

  if (!subtaskForm || !taskList.contains(subtaskForm)) {
    return;
  }

  event.preventDefault();

  const task = subtaskForm.closest(".task-item");
  const taskId = task.dataset.id;

  const title = subtaskForm.elements.title.value.trim();

  if (!title) {
    return;
  }

  const addButton = subtaskForm.querySelector('button[type="submit"]');

  addButton.disabled = true;

  try {
    const response = await fetch(
      `http://localhost:8000/tasks/${taskId}/subtasks`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify({
          title: title,
        }),
      },
    );

    const subtaskData = await response.json();

    if (!response.ok) {
      throw new Error(subtaskData.detail || "Failed to create subtask.");
    }

    const subtasksContainer = subtaskForm.parentElement;

    // Remove empty message
    const emptyMessage = subtasksContainer.querySelector(
      ".subtask-empty-message",
    );

    if (emptyMessage) {
      emptyMessage.remove();
    }

    // Find or create subtasks list
    let list = subtasksContainer.querySelector("ul");

    if (!list) {
      list = document.createElement("ul");
      subtasksContainer.insertBefore(list, subtaskForm);
    }

    // Create new subtask element
    const item = createSubtaskElement(subtaskData);

    list.appendChild(item);

    subtaskForm.reset();

    console.log("Subtask created successfully!");
  } catch (error) {
    console.error("Error creating subtask:", error);
    alert(error.message);
  } finally {
    addButton.disabled = false;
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
// Create a subtask element
function createSubtaskElement(subtaskData) {
  const item = document.createElement("li");
  item.classList.add("subtask-item");

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.classList.add("subtask-checkbox");

  checkbox.checked = subtaskData.completed;
  checkbox.dataset.id = subtaskData.id;

  const title = document.createElement("span");
  title.classList.add("subtask-title");
  title.textContent = subtaskData.title;

  if (subtaskData.completed) {
    title.classList.add("completed");
  }

  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.classList.add("subtask-delete");
  deleteButton.textContent = "Delete";
  deleteButton.dataset.id = subtaskData.id;

  item.appendChild(checkbox);
  item.appendChild(title);
  item.appendChild(deleteButton);

  return item;
}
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

  // Create subtasks button
  const subtasksButton = document.createElement("button");

  subtasksButton.type = "button";
  subtasksButton.classList.add("task-subtasks-toggle");
  subtasksButton.textContent = "Subtasks";

  // Create subtasks container
  const subtasksList = document.createElement("div");

  subtasksList.classList.add("subtask-list");
  subtasksList.hidden = true;

  // Add subtasks elements to task info
  taskInfo.appendChild(subtasksButton);
  taskInfo.appendChild(subtasksList);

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
