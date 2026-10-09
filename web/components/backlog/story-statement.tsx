type StoryStatementProps = {
  story: { role: string | null; need: string | null; benefit: string | null };
};

function StoryStatement({ story }: StoryStatementProps) {
  return (
    <p className="text-sm leading-relaxed text-muted-foreground">
      Como <span className="font-medium text-foreground">{story.role || "—"}</span>, quiero{" "}
      <span className="font-medium text-foreground">{story.need || "—"}</span>, para{" "}
      <span className="font-medium text-foreground">{story.benefit || "—"}</span>
    </p>
  );
}

export { StoryStatement };
