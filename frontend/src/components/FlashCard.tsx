import type { CardRead } from "../client";
import { cn } from "./ui/cn";

function Face({
  label,
  text,
  notes,
  lang,
  hidden,
  className,
}: {
  label: string;
  text: string;
  notes?: string | null;
  lang: string;
  hidden: boolean;
  className: string;
}) {
  return (
    <span
      aria-hidden={hidden}
      className={cn(
        "absolute inset-0 flex flex-col items-center justify-center gap-4 overflow-hidden rounded-3xl p-6 shadow-xl backface-hidden",
        className,
      )}
    >
      <span className="text-xs font-semibold tracking-[0.2em] uppercase opacity-60">{label}</span>
      <span
        lang={lang}
        className="max-w-full text-center text-[clamp(1.5rem,7vmin,3rem)] leading-tight font-bold text-balance break-words"
      >
        {text}
      </span>
      {notes && (
        <span className="max-w-full border-t border-white/30 pt-3 text-center text-sm text-balance break-words sm:text-base">
          <span className="sr-only">Notes: </span>
          {notes}
        </span>
      )}
    </span>
  );
}

export function FlashCard({
  card,
  flipped,
  englishFirst,
}: {
  card: CardRead;
  flipped: boolean;
  englishFirst: boolean;
}) {
  const french = { label: "Français", text: card.french, lang: "fr" };
  const english = { label: "English", text: card.english, lang: "en" };
  const [front, back] = englishFirst ? [english, french] : [french, english];

  return (
    <span className="block size-full perspective-distant">
      <span
        className={cn(
          "relative block size-full transition-transform duration-500 transform-3d motion-reduce:transition-none",
          flipped && "rotate-y-180",
        )}
      >
        <Face
          {...front}
          hidden={flipped}
          className="border border-slate-200 bg-white text-slate-900"
        />
        <Face
          {...back}
          notes={card.notes}
          hidden={!flipped}
          className="rotate-y-180 bg-indigo-600 text-white"
        />
      </span>
    </span>
  );
}
