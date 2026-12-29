// @vitest-environment jsdom
import { render } from "@testing-library/react";
import { expect, test } from "vitest";

import { FlashCard } from "./FlashCard";

test("swaps the languages but keeps notes on the back", () => {
  const card = { id: 1, english: "cat", french: "chat", notes: "masculine" };
  const { container } = render(<FlashCard card={card} flipped={false} englishFirst />);

  const front = container.querySelector('[aria-hidden="false"]');
  const back = container.querySelector('[aria-hidden="true"]');

  expect(front?.textContent).toBe("Englishcat");
  expect(back?.textContent).toBe("FrançaischatNotes: masculine");
});
