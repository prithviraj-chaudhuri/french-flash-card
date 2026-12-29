import { cn } from "./ui/cn";

const OPTIONS = [
  { englishFirst: false, label: "French → English" },
  { englishFirst: true, label: "English → French" },
];

export function LanguageToggle({
  englishFirst,
  onChange,
}: {
  englishFirst: boolean;
  onChange: (englishFirst: boolean) => void;
}) {
  return (
    <div
      role="group"
      aria-label="Translation direction"
      className="inline-flex rounded-full bg-slate-200 p-1"
    >
      {OPTIONS.map((option) => (
        <button
          key={option.label}
          type="button"
          aria-pressed={option.englishFirst === englishFirst}
          className={cn(
            "cursor-pointer rounded-full px-3 py-1.5 text-xs font-semibold whitespace-nowrap text-slate-600 transition focus-visible:outline-4 focus-visible:outline-indigo-400 sm:px-4 sm:text-sm [@media(max-height:500px)]:py-0.5",
            option.englishFirst === englishFirst && "bg-white text-indigo-700 shadow",
          )}
          onClick={() => onChange(option.englishFirst)}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
