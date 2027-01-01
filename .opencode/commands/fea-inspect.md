---
description: Player.log ve VTA teşhisini salt-okunur inspector subagent'ında çalıştırır
agent: feaskin-inspector
subagent: true
---

`$ARGUMENTS` konusunu Fea Skin projesi için teşhis et. Argüman verilmemişse FM27 Player.log ve ilgili VTA/bundle hatalarını incele.

Görev:
- Önce `AGENTS.md`, `docs/MATCH-FACES-PLAYBOOK.md` ve gerekiyorsa `docs/MATCH-BOARD-PLAYBOOK.md` dosyalarını oku.
- FM27 sürecini yalnızca okuma amaçlı kontrol et ve raporla; hiçbir dosyayı değiştirme, build/patch/deploy çalıştırma, arka plan görevi başlatma.
- Player.log içindeki exception/stack trace satırlarını dosya yolu ve satır numarasıyla kanıtla.
- VTA/bundle analizinde RefIds sıralaması, eksik/mükerrer rid, `TextBinding` / `m_argumentBytes` bayt hizalaması ve çalışan referans düğümle alan alan farkı kontrol et.
- Bulguları kısa ve kanıta dayalı raporla: kök neden, kesin fark, ilgili dosya/rid/bayt kanıtı ve önerilen düzeltme.
