"use client";

import { useSyncExternalStore } from "react";

import type { ApiUser } from "@/lib/api/types";

const USER_KEY = "spb_user";

// useSyncExternalStore requires getSnapshot() to return the same reference
// when nothing changed (or it loops). localStorage.getItem + JSON.parse
// would allocate a new object every call, so we cache by the raw string.
let cachedRaw: string | null = null;
let cachedUser: ApiUser | null = null;

function getSnapshot(): ApiUser | null {
  let raw: string | null;
  try {
    raw = localStorage.getItem(USER_KEY);
  } catch {
    raw = null;
  }

  if (raw !== cachedRaw) {
    cachedRaw = raw;
    try {
      cachedUser = raw ? (JSON.parse(raw) as ApiUser) : null;
    } catch {
      cachedUser = null;
    }
  }

  return cachedUser;
}

function getServerSnapshot(): ApiUser | null {
  return null;
}

function subscribe(callback: () => void) {
  window.addEventListener("storage", callback);
  return () => window.removeEventListener("storage", callback);
}

function useCurrentUser() {
  const user = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  return { user };
}

export { useCurrentUser };
