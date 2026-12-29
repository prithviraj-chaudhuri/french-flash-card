import { ArrowRight, RotateCw } from "lucide-react";
import { AnimatePresence } from "motion/react";
import { useEffect, useState } from "react";

import { LanguageToggle } from "../components/LanguageToggle";
import { SwipeableCard, type SwipeDirection } from "../components/SwipeableCard";
import { Button } from "../components/ui/button";
import { useDeck } from "../hooks/useDeck";

export function FlashcardsPage() {
  const { card, nextCard, round, index, total, isError, retry, next } = useDeck();
  const [flipped, setFlipped] = useState(false);
  const [direction, setDirection] = useState<SwipeDirection>(1);

  const [englishFirst, setEnglishFirst] = useState(false);

  const flip = () => setFlipped((value) => !value);

  function changeLanguage(value: boolean) {
    setEnglishFirst(value);
    setFlipped(false);
  }

  function advance(swipeDirection: SwipeDirection) {
    setDirection(swipeDirection);
    setFlipped(false);
    next();
  }

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
      if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
        advance(event.key === "ArrowRight" ? 1 : -1);
      } else if (
        (event.key === " " || event.key === "Enter") &&
        // A focused button already handles these keys.
        !(event.target instanceof HTMLButtonElement)
      ) {
        event.preventDefault();
        flip();
      }
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  });

  return (
    <main className="mx-auto flex h-dvh min-h-80 w-full max-w-xl flex-col items-center justify-center gap-4 overflow-hidden px-6 py-4 sm:gap-6 sm:py-8 [@media(max-height:500px)]:gap-2 [@media(max-height:500px)]:py-2">
      <header className="w-full max-w-md text-center">
        <h1 className="text-2xl font-bold tracking-tight sm:text-3xl [@media(max-height:500px)]:text-lg">
          French Flash Cards
        </h1>
        <div className="mt-2 [@media(max-height:500px)]:mt-1">
          <LanguageToggle englishFirst={englishFirst} onChange={changeLanguage} />
        </div>
        <p className="mt-1 text-sm text-slate-500" aria-live="polite">
          {total > 0 ? `Card ${index + 1} of ${total} · Round ${round}` : "\u00a0"}
        </p>
        <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-200">
          <div
            className="h-full bg-indigo-600 transition-[width]"
            style={{ width: total > 0 ? `${((index + 1) / total) * 100}%` : 0 }}
          />
        </div>
      </header>

      <section className="relative min-h-0 w-full max-w-sm flex-1 sm:max-h-[32rem] sm:max-w-md">
        {nextCard && (
          <div
            aria-hidden
            className="absolute inset-0 translate-y-4 scale-95 rounded-3xl border border-slate-200 bg-white shadow-md"
          />
        )}
        <AnimatePresence initial={false} custom={direction}>
          {card && (
            <SwipeableCard
              key={`${round}-${card.id}`}
              card={card}
              flipped={flipped}
              englishFirst={englishFirst}
              direction={direction}
              onFlip={flip}
              onSwipe={advance}
            />
          )}
        </AnimatePresence>
        {!card && (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            {isError ? (
              <>
                <p role="alert">Could not load the cards.</p>
                <Button onClick={retry}>Try again</Button>
              </>
            ) : (
              <p role="status">Loading cards…</p>
            )}
          </div>
        )}
      </section>

      <footer className="flex flex-col items-center gap-2 pt-2">
        <div className="flex gap-3">
          <Button variant="outline" size="lg" onClick={flip} disabled={!card}>
            <RotateCw aria-hidden className="size-5" />
            Flip
          </Button>
          <Button size="lg" onClick={() => advance(1)} disabled={!card}>
            Next
            <ArrowRight aria-hidden className="size-5" />
          </Button>
        </div>
        <p className="text-center text-xs text-slate-500 [@media(max-height:500px)]:hidden">
          Tap to flip · Swipe for the next card
        </p>
      </footer>
    </main>
  );
}
