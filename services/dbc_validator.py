def detect_overlap(db):
    overlap_map = {}
    logs = []

    for msg in db.messages:
        groups = {}

        for sig in msg.signals:
            mux = sig.multiplexer_ids
            key = tuple(mux) if mux else ("NO_MUX",)

            groups.setdefault(key, []).append(sig)

        for group_key, signals in groups.items():
            used_bits = {}

            for sig in signals:
                for i in range(sig.start, sig.start + sig.length):
                    if i in used_bits:
                        overlap_map[sig.name] = True
                        overlap_map[used_bits[i]] = True

                        logs.append(
                            f"⚠️ Overlap in {msg.name} "
                            f"[MUX={group_key}] → {sig.name} & {used_bits[i]}"
                        )
                    else:
                        used_bits[i] = sig.name

    return overlap_map, logs