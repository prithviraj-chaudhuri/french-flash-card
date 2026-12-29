// @vitest-environment jsdom
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, renderHook, waitFor } from "@testing-library/react";
import { createElement, type ReactNode } from "react";
import { expect, test, vi } from "vitest";

import { getDeck } from "../client";
import { useDeck } from "./useDeck";

vi.mock("../client", () => ({ getDeck: vi.fn() }));

const card = (id: number) => ({ id, english: `english ${id}`, french: `french ${id}` });

test("deals the whole deck before requesting a new one", async () => {
  vi.mocked(getDeck).mockImplementation((async (options) => {
    const ids = options?.query?.previous_id ? [1, 3, 2] : [1, 2, 3];
    return { data: { cards: ids.map(card), source: "json" } };
  }) as typeof getDeck);
  const queryClient = new QueryClient();
  const { result } = renderHook(useDeck, {
    wrapper: ({ children }: { children: ReactNode }) =>
      createElement(QueryClientProvider, { client: queryClient }, children),
  });

  const seen: number[] = [];
  for (let step = 0; step < 6; step++) {
    await waitFor(() => expect(result.current.card).toBeDefined());
    seen.push(result.current.card.id);
    act(() => result.current.next());
  }

  expect(seen).toEqual([1, 2, 3, 1, 3, 2]);
  expect(vi.mocked(getDeck).mock.calls[1][0]?.query?.previous_id).toBe(3);
});
