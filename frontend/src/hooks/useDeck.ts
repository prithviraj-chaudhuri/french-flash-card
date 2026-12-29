import { queryOptions, useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { getDeck } from "../client";

function deckOptions(round: number, previousId?: number) {
  return queryOptions({
    queryKey: ["deck", round, previousId],
    queryFn: async () => {
      const { data } = await getDeck({
        query: { previous_id: previousId },
        throwOnError: true,
      });
      return data;
    },
    // A deck must not reshuffle underneath the user.
    staleTime: Infinity,
  });
}

/** Deals a shuffled deck card by card, fetching a new one once all have been seen. */
export function useDeck() {
  const [position, setPosition] = useState<{
    round: number;
    index: number;
    previousId?: number;
  }>({ round: 1, index: 0 });
  const { round, index, previousId } = position;

  const deck = useQuery(deckOptions(round, previousId));
  const cards = deck.data?.cards ?? [];
  const isLast = cards.length > 0 && index === cards.length - 1;
  const lastId = isLast ? cards[index].id : undefined;

  // Prefetch the next deck so the reshuffle is seamless.
  const upcoming = useQuery({ ...deckOptions(round + 1, lastId), enabled: isLast });

  function next() {
    if (cards.length === 0) return;
    setPosition(
      isLast
        ? { round: round + 1, index: 0, previousId: lastId }
        : { round, index: index + 1, previousId },
    );
  }

  return {
    card: cards[index],
    nextCard: isLast ? upcoming.data?.cards[0] : cards[index + 1],
    round,
    index,
    total: cards.length,
    isError: deck.isError,
    retry: () => void deck.refetch(),
    next,
  };
}
