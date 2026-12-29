import { motion, useMotionValue, useTransform, type PanInfo, type Variants } from "motion/react";
import { useRef } from "react";

import type { CardRead } from "../client";
import { FlashCard } from "./FlashCard";

export type SwipeDirection = -1 | 1;

const SWIPE_DISTANCE = 100;
const SWIPE_VELOCITY = 500;
const FLICK_DISTANCE = 50;

const variants: Variants = {
  enter: { scale: 0.95, y: 16 },
  center: { scale: 1, y: 0, zIndex: 1 },
  exit: (direction: SwipeDirection) => ({
    x: direction * window.innerWidth,
    opacity: 0,
    zIndex: 2,
    transition: { duration: 0.35 },
  }),
};

export function SwipeableCard({
  card,
  flipped,
  englishFirst,
  direction,
  onFlip,
  onSwipe,
}: {
  card: CardRead;
  flipped: boolean;
  englishFirst: boolean;
  direction: SwipeDirection;
  onFlip: () => void;
  onSwipe: (direction: SwipeDirection) => void;
}) {
  const x = useMotionValue(0);
  const rotate = useTransform(x, [-300, 300], [-18, 18]);
  const dragged = useRef(false);

  function handleDragEnd(_: unknown, { offset, velocity }: PanInfo) {
    const distance = Math.abs(offset.x);
    const flicked =
      distance > FLICK_DISTANCE &&
      Math.abs(velocity.x) > SWIPE_VELOCITY &&
      // Flicking back towards the centre cancels the swipe.
      offset.x * velocity.x > 0;
    if (distance > SWIPE_DISTANCE || flicked) onSwipe(offset.x > 0 ? 1 : -1);
  }

  return (
    <motion.div
      className="absolute inset-0 cursor-grab active:cursor-grabbing"
      style={{ x, rotate }}
      custom={direction}
      variants={variants}
      initial="enter"
      animate="center"
      exit="exit"
      drag="x"
      dragSnapToOrigin
      onPointerDown={() => (dragged.current = false)}
      onDragStart={() => (dragged.current = true)}
      onDragEnd={handleDragEnd}
    >
      <button
        type="button"
        className="block size-full cursor-[inherit] rounded-3xl select-none focus-visible:outline-4 focus-visible:outline-offset-4 focus-visible:outline-indigo-400"
        // Releasing a drag also fires a click; keyboard clicks have detail 0.
        onClick={(event) => {
          if (event.detail === 0 || !dragged.current) onFlip();
        }}
      >
        <FlashCard
          // Remount on a direction change so no flip animation reveals the answer.
          key={String(englishFirst)}
          card={card}
          flipped={flipped}
          englishFirst={englishFirst}
        />
        <span className="sr-only">Flip card</span>
      </button>
    </motion.div>
  );
}
