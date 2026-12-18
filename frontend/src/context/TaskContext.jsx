
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import {
  fetchTasks,
  saveTasks,
  updateTaskStatusRequest,
  deleteTaskRequest,
  clearTasksRequest,
} from "../api";

const TaskContext = createContext(null);

const STORAGE_KEY = "meeting_tasks";
const MIGRATION_KEY = "meeting_tasks_PostgreSQL_migrated_v1";

const VALID_PRIORITIES = ["High", "Medium", "Low"];
const VALID_STATUSES = ["Pending", "In Progress", "Completed"];

function normalizeTask(task) {
  if (!task || typeof task.task !== "string" || !task.task.trim()) {
    return null;
  }

  return {
    ...(task.id ? { id: String(task.id) } : {}),
    task: task.task.trim(),
    owner: typeof task.owner === "string" ? task.owner : "",
    deadline: typeof task.deadline === "string" ? task.deadline : "",
    priority: VALID_PRIORITIES.includes(task.priority)
      ? task.priority
      : "Medium",
    status: VALID_STATUSES.includes(task.status)
      ? task.status
      : "Pending",
  };
}

function readLegacyTasks() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    const parsed = saved ? JSON.parse(saved) : [];

    return Array.isArray(parsed)
      ? parsed.map(normalizeTask).filter(Boolean)
      : [];
  } catch {
    return [];
  }
}

async function loadAndMigrateTasks() {
  // PostgreSQL is the source of truth.
  let databaseTasks = await fetchTasks();

  let migrationComplete = false;

  try {
    migrationComplete = localStorage.getItem(MIGRATION_KEY) === "true";
  } catch {
    // Continue with the database if browser storage is unavailable.
  }

  if (!migrationComplete) {
    const legacyTasks = readLegacyTasks();
    const existingIds = new Set(
      databaseTasks.map((task) => String(task.id))
    );

    // Import only legacy tasks that are not already in PostgreSQL.
    const tasksToMigrate = legacyTasks.filter(
      (task) => !task.id || !existingIds.has(String(task.id))
    );

    if (tasksToMigrate.length > 0) {
      await saveTasks(tasksToMigrate);
      databaseTasks = await fetchTasks();
    }

    // Mark migration complete only after the database operations succeed.
    try {
      localStorage.setItem(MIGRATION_KEY, "true");
    } catch {
      // The database remains authoritative if browser storage is unavailable.
    }
  }

  return databaseTasks;
}

export function TaskProvider({ children }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const initializationRef = useRef(null);

  const refreshTasks = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const loadedTasks = await loadAndMigrateTasks();
      setTasks(loadedTasks);
      return loadedTasks;
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
          "Could not load tasks from PostgreSQL. Check that the backend is running."
      );
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Avoid starting migration twice during React Strict Mode effect replay.
    if (!initializationRef.current) {
      initializationRef.current = loadAndMigrateTasks();
    }

    let active = true;

    initializationRef.current
      .then((loadedTasks) => {
        if (active) {
          setTasks(loadedTasks);
          setError("");
        }
      })
      .catch((err) => {
        if (active) {
          setError(
            err?.response?.data?.detail ||
              "Could not load tasks from PostgreSQL. Check that the backend is running."
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const addTasks = useCallback(async (newTasks) => {
    const normalized = newTasks
      .map(normalizeTask)
      .filter(Boolean);

    if (normalized.length === 0) {
      throw new Error("There are no valid tasks to save.");
    }

    setError("");

    try {
      const savedTasks = await saveTasks(normalized);

      setTasks((current) => [...savedTasks, ...current]);
      return savedTasks;
    } catch (err) {
      setError(
        err?.response?.data?.detail || "Could not save tasks to PostgreSQL."
      );
      throw err;
    }
  }, []);

  const updateTaskStatus = useCallback(async (id, status) => {
    if (!VALID_STATUSES.includes(status)) {
      throw new Error("Invalid task status.");
    }

    setError("");

    try {
      const updatedTask = await updateTaskStatusRequest(id, status);

      setTasks((current) =>
        current.map((task) =>
          String(task.id) === String(id) ? updatedTask : task
        )
      );

      return updatedTask;
    } catch (err) {
      setError(
        err?.response?.data?.detail || "Could not update the task."
      );
      throw err;
    }
  }, []);

  const deleteTask = useCallback(async (id) => {
    setError("");

    try {
      await deleteTaskRequest(id);

      setTasks((current) =>
        current.filter((task) => String(task.id) !== String(id))
      );
    } catch (err) {
      setError(
        err?.response?.data?.detail || "Could not delete the task."
      );
      throw err;
    }
  }, []);

  const clearTasks = useCallback(async () => {
    setError("");

    try {
      await clearTasksRequest();
      setTasks([]);
    } catch (err) {
      setError(
        err?.response?.data?.detail || "Could not clear tasks."
      );
      throw err;
    }
  }, []);

  const stats = useMemo(
    () => ({
      total: tasks.length,
      pending: tasks.filter((task) => task.status === "Pending").length,
      inProgress: tasks.filter(
        (task) => task.status === "In Progress"
      ).length,
      completed: tasks.filter(
        (task) => task.status === "Completed"
      ).length,
    }),
    [tasks]
  );

  const value = useMemo(
    () => ({
      tasks,
      stats,
      loading,
      error,
      refreshTasks,
      addTasks,
      updateTaskStatus,
      deleteTask,
      clearTasks,
    }),
    [
      tasks,
      stats,
      loading,
      error,
      refreshTasks,
      addTasks,
      updateTaskStatus,
      deleteTask,
      clearTasks,
    ]
  );

  return (
    <TaskContext.Provider value={value}>
      {children}
    </TaskContext.Provider>
  );
}

export function useTasks() {
  const context = useContext(TaskContext);

  if (!context) {
    throw new Error("useTasks must be used inside TaskProvider.");
  }

  return context;
}
