import { useNavigate as useRouterNavigate } from "react-router-dom";

import { api } from "@/api/client";
import { clearSessionToken } from "@/lib/api";

/**
 * `navigate(route)` in the preview posted a message to the host. Here it is
 * real routing, so the route slug the screen was written against has to
 * become the router path the scaffold mounted it at. This mirrors
 * `route_to_url_path` on the Python side; the two must agree or a link goes
 * nowhere.
 */
export function toPath(route: string): string {
  const trimmed = route.trim().replace(/^\/+|\/+$/g, "");
  if (!trimmed) return "/";
  return (
    "/" +
    trimmed
      .split("/")
      .map((segment) =>
        segment.startsWith(":")
          ? segment
          : segment
              .toLowerCase()
              .replace(/[^a-z0-9]+/g, "-")
              .replace(/^-|-$/g, ""),
      )
      .join("/")
  );
}

/** Switch persona: revoke the token on the server, forget it here, return to the picker. */
export function useSwitchPersona(): () => Promise<void> {
  const navigate = useNavigate();
  return async () => {
    try {
      await api.DELETE("/sessions/current");
    } finally {
      clearSessionToken();
      navigate("persona-picker");
    }
  };
}

export function useNavigate(): (route: string) => void {
  const navigate = useRouterNavigate();
  return (route: string) => navigate(toPath(route));
}
