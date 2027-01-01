import { Card } from "../components/ui";
import { useI18n } from "../i18n";

export function Changelog() {
  const { t } = useI18n();
  const sections = [
    { title: t.changelog.v034Title, items: t.changelog.v034Items },
    { title: t.changelog.v033Title, items: t.changelog.v033Items },
    { title: t.changelog.v032Title, items: t.changelog.v032Items },
    { title: t.changelog.v031Title, items: t.changelog.v031Items },
    { title: t.changelog.v030Title, items: t.changelog.v030Items },
    { title: t.changelog.v010Title, items: t.changelog.v010Items },
  ];

  return (
    <div className="scroll-area min-h-0 flex-1 px-5 py-6 sm:px-8 md:px-10 md:py-8">
      <div className="mx-auto max-w-[820px] space-y-4">
        <div>
          <h1 className="title">{t.changelog.title}</h1>
          <p className="mt-1 text-text-soft">{t.changelog.subtitle}</p>
        </div>

        {sections.map((sec) => (
          <Card key={sec.title} className="space-y-2 text-[13.5px] text-text-soft">
            <h2 className="card-title">{sec.title}</h2>
            <ul className="list-disc space-y-1 pl-5">
              {sec.items.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </Card>
        ))}
      </div>
    </div>
  );
}
