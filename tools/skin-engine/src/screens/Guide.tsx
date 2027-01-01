import { Card } from "../components/ui";
import { useI18n } from "../i18n";

export function Guide({ profileCount = 103 }: { profileCount?: number }) {
  const { t } = useI18n();
  return (
    <div className="scroll-area min-h-0 flex-1 px-5 py-6 sm:px-8 md:px-10 md:py-8">
      <div className="mx-auto max-w-[820px] space-y-4">
        <div>
          <h1 className="title">{t.guide.title}</h1>
          <p className="mt-1 text-text-soft">{t.guide.subtitle}</p>
        </div>

        <Card className="space-y-2 text-[13.5px] text-text-soft">
          <h2 className="card-title">{t.guide.step1Title}</h2>
          <p>{t.guide.step1Line1}</p>
          <p>{t.guide.step1Line2}</p>
          <p>{t.guide.step1Line3}</p>
        </Card>

        <Card className="space-y-2 text-[13.5px] text-text-soft">
          <h2 className="card-title">{t.guide.step2Title(profileCount)}</h2>
          <p>{t.guide.step2Line1}</p>
          <p>{t.guide.step2Line2}</p>
        </Card>

        <Card className="space-y-2 text-[13.5px] text-text-soft">
          <h2 className="card-title">{t.guide.step3Title}</h2>
          <p>{t.guide.step3Win}</p>
          <p>{t.guide.step3Linux}</p>
          <p>{t.guide.step3Mac}</p>
        </Card>
      </div>
    </div>
  );
}
