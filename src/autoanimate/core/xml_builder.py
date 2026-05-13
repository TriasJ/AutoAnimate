from __future__ import annotations

from lxml import etree

from autoanimate.constants import EFFECT_CATEGORY, FLY_FORMULAS, qn
from autoanimate.core.id_allocator import CtnIdAllocator
from autoanimate.models import AnimationEffect


_TRIGGER_TO_NODE_TYPE = {
    "onClick": "clickEffect",
    "withPrev": "withEffect",
    "afterPrev": "afterEffect",
}


class TimingTreeBuilder:

    def build(self, effects: list[AnimationEffect]) -> etree._Element:
        self._ids = CtnIdAllocator()
        self._grp_id = 0
        click_groups = self._group_by_trigger(effects)

        timing = etree.Element(qn("p:timing"))
        tn_lst = etree.SubElement(timing, qn("p:tnLst"))
        par = etree.SubElement(tn_lst, qn("p:par"))
        root_ctn = etree.SubElement(par, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": "indefinite",
            "restart": "never",
            "nodeType": "tmRoot",
        })
        root_child_tn_lst = etree.SubElement(root_ctn, qn("p:childTnLst"))

        seq = etree.SubElement(root_child_tn_lst, qn("p:seq"), attrib={
            "concurrent": "1",
            "nextAc": "seek",
        })
        seq_ctn = etree.SubElement(seq, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": "indefinite",
            "nodeType": "mainSeq",
        })
        main_child_tn_lst = etree.SubElement(seq_ctn, qn("p:childTnLst"))

        for delay_type, group in click_groups:
            self._build_click_group(main_child_tn_lst, delay_type, group)

        self._build_prev_next_cond_lists(seq)

        return timing

    def _group_by_trigger(
        self, effects: list[AnimationEffect],
    ) -> list[tuple[str, list[AnimationEffect]]]:
        """Group effects into click groups.

        Each group is (delay_type, [effects]):
          - onClick  -> "indefinite" (waits for click)
          - afterPrev -> "0" (auto-starts after previous group finishes)
          - withPrev  -> merged into the previous group
        """
        groups: list[tuple[str, list[AnimationEffect]]] = []
        for effect in effects:
            if effect.trigger == "withPrev" and groups:
                groups[-1][1].append(effect)
            elif effect.trigger == "afterPrev" and groups:
                groups.append(("0", [effect]))
            else:
                groups.append(("indefinite", [effect]))
        return groups

    def _build_click_group(
        self,
        parent: etree._Element,
        delay_type: str,
        group: list[AnimationEffect],
    ) -> None:
        group_par = etree.SubElement(parent, qn("p:par"))
        group_ctn = etree.SubElement(group_par, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "fill": "hold",
        })
        st_cond_lst = etree.SubElement(group_ctn, qn("p:stCondLst"))
        etree.SubElement(st_cond_lst, qn("p:cond"), attrib={"delay": delay_type})

        group_child_tn_lst = etree.SubElement(group_ctn, qn("p:childTnLst"))

        for effect in group:
            self._build_effect(group_child_tn_lst, effect)

    def _build_effect(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
    ) -> None:
        effect_par = etree.SubElement(parent, qn("p:par"))

        node_type = _TRIGGER_TO_NODE_TYPE[effect.trigger]
        attrib = {
            "id": str(self._ids.next()),
            "presetID": str(effect.preset_id),
            "presetClass": effect.preset_class,
            "presetSubtype": str(effect.preset_subtype),
            "fill": "hold",
            "grpId": str(self._grp_id),
            "nodeType": node_type,
        }
        effect_ctn = etree.SubElement(effect_par, qn("p:cTn"), attrib=attrib)
        self._grp_id += 1

        delay = str(effect.delay_ms) if effect.trigger == "afterPrev" else "0"
        st_cond_lst = etree.SubElement(effect_ctn, qn("p:stCondLst"))
        etree.SubElement(st_cond_lst, qn("p:cond"), attrib={"delay": delay})

        child_tn_lst = etree.SubElement(effect_ctn, qn("p:childTnLst"))

        if effect.preset_class == "path":
            self._build_motion_path(child_tn_lst, effect)
            return

        if effect.preset_class == "exit":
            self._build_exit_effect(child_tn_lst, effect)
            return

        if effect.preset_class == "emph":
            self._build_emphasis_effect(child_tn_lst, effect)
            return

        # Entrance effects: dispatch by category
        category = EFFECT_CATEGORY.get(effect.preset_id, "filter")

        if category == "appear":
            self._build_visibility_set(child_tn_lst, effect, "visible")
        elif category == "fly":
            self._build_visibility_set(child_tn_lst, effect, "visible")
            self._build_fly_anim(child_tn_lst, effect)
        else:
            self._build_visibility_set(child_tn_lst, effect, "visible")
            self._build_anim_effect(child_tn_lst, effect, "in")

    def _build_exit_effect(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
    ) -> None:
        category = EFFECT_CATEGORY.get(effect.preset_id, "filter")
        if category == "appear":
            self._build_visibility_set(parent, effect, "hidden")
        elif category == "fly":
            self._build_fly_anim(parent, effect, reverse=True)
            self._build_visibility_set(parent, effect, "hidden")
        else:
            self._build_anim_effect(parent, effect, "out")
            self._build_visibility_set(parent, effect, "hidden")

    def _build_emphasis_effect(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
    ) -> None:
        self._build_anim_effect(parent, effect, "in")

    def _build_visibility_set(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
        value: str,
    ) -> None:
        p_set = etree.SubElement(parent, qn("p:set"))
        c_bhvr = etree.SubElement(p_set, qn("p:cBhvr"))

        ctn = etree.SubElement(c_bhvr, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": "1",
            "fill": "hold",
        })
        st_cond_lst = etree.SubElement(ctn, qn("p:stCondLst"))
        etree.SubElement(st_cond_lst, qn("p:cond"), attrib={"delay": "0"})

        tgt_el = etree.SubElement(c_bhvr, qn("p:tgtEl"))
        etree.SubElement(tgt_el, qn("p:spTgt"), attrib={
            "spid": str(effect.target_shape_id),
        })

        attr_name_lst = etree.SubElement(c_bhvr, qn("p:attrNameLst"))
        attr_name = etree.SubElement(attr_name_lst, qn("p:attrName"))
        attr_name.text = "style.visibility"

        to = etree.SubElement(p_set, qn("p:to"))
        etree.SubElement(to, qn("p:strVal"), attrib={"val": value})

    def _build_anim_effect(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
        transition: str,
    ) -> None:
        filter_name = effect.filter_name or "fade"

        anim_effect = etree.SubElement(parent, qn("p:animEffect"), attrib={
            "transition": transition,
            "filter": filter_name,
        })
        c_bhvr = etree.SubElement(anim_effect, qn("p:cBhvr"))
        etree.SubElement(c_bhvr, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": str(effect.duration_ms),
        })
        tgt_el = etree.SubElement(c_bhvr, qn("p:tgtEl"))
        etree.SubElement(tgt_el, qn("p:spTgt"), attrib={
            "spid": str(effect.target_shape_id),
        })

    def _build_fly_anim(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
        reverse: bool = False,
    ) -> None:
        """Build <p:anim> elements for fly-in/fly-out (animates ppt_x and ppt_y)."""
        formulas = FLY_FORMULAS.get(effect.preset_subtype, ("#ppt_x", "1+#ppt_h/2"))
        start_x, start_y = formulas

        if reverse:
            # Exit: animate FROM original TO off-screen
            x_from, x_to = "#ppt_x", start_x
            y_from, y_to = "#ppt_y", start_y
        else:
            # Entrance: animate FROM off-screen TO original
            x_from, x_to = start_x, "#ppt_x"
            y_from, y_to = start_y, "#ppt_y"

        self._build_property_anim(parent, effect, "ppt_x", x_from, x_to)
        self._build_property_anim(parent, effect, "ppt_y", y_from, y_to)

    def _build_property_anim(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
        attr_name: str,
        from_val: str,
        to_val: str,
    ) -> None:
        """Build a single <p:anim> element that animates a property from one value to another."""
        anim = etree.SubElement(parent, qn("p:anim"), attrib={
            "calcmode": "lin",
            "valueType": "num",
        })
        c_bhvr = etree.SubElement(anim, qn("p:cBhvr"), attrib={
            "additive": "base",
        })
        etree.SubElement(c_bhvr, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": str(effect.duration_ms),
            "fill": "hold",
        })
        tgt_el = etree.SubElement(c_bhvr, qn("p:tgtEl"))
        etree.SubElement(tgt_el, qn("p:spTgt"), attrib={
            "spid": str(effect.target_shape_id),
        })
        attr_name_lst = etree.SubElement(c_bhvr, qn("p:attrNameLst"))
        an = etree.SubElement(attr_name_lst, qn("p:attrName"))
        an.text = attr_name

        tav_lst = etree.SubElement(anim, qn("p:tavLst"))

        tav_start = etree.SubElement(tav_lst, qn("p:tav"), attrib={"tm": "0"})
        val_start = etree.SubElement(tav_start, qn("p:val"))
        etree.SubElement(val_start, qn("p:strVal"), attrib={"val": from_val})

        tav_end = etree.SubElement(tav_lst, qn("p:tav"), attrib={"tm": "100000"})
        val_end = etree.SubElement(tav_end, qn("p:val"))
        etree.SubElement(val_end, qn("p:strVal"), attrib={"val": to_val})

    def _build_motion_path(
        self,
        parent: etree._Element,
        effect: AnimationEffect,
    ) -> None:
        path = effect.motion_path or "M 0 0 L 0.25 0 E"

        anim_motion = etree.SubElement(parent, qn("p:animMotion"), attrib={
            "origin": "layout",
            "path": path,
            "pathEditMode": "relative",
        })
        c_bhvr = etree.SubElement(anim_motion, qn("p:cBhvr"))
        etree.SubElement(c_bhvr, qn("p:cTn"), attrib={
            "id": str(self._ids.next()),
            "dur": str(effect.duration_ms),
            "fill": "hold",
        })
        tgt_el = etree.SubElement(c_bhvr, qn("p:tgtEl"))
        etree.SubElement(tgt_el, qn("p:spTgt"), attrib={
            "spid": str(effect.target_shape_id),
        })
        attr_name_lst = etree.SubElement(c_bhvr, qn("p:attrNameLst"))
        attr_x = etree.SubElement(attr_name_lst, qn("p:attrName"))
        attr_x.text = "ppt_x"
        attr_y = etree.SubElement(attr_name_lst, qn("p:attrName"))
        attr_y.text = "ppt_y"

    def _build_prev_next_cond_lists(self, seq: etree._Element) -> None:
        prev_cond_lst = etree.SubElement(seq, qn("p:prevCondLst"))
        prev_cond = etree.SubElement(prev_cond_lst, qn("p:cond"), attrib={
            "evt": "onPrev",
            "delay": "0",
        })
        prev_tgt = etree.SubElement(prev_cond, qn("p:tgtEl"))
        etree.SubElement(prev_tgt, qn("p:sldTgt"))

        next_cond_lst = etree.SubElement(seq, qn("p:nextCondLst"))
        next_cond = etree.SubElement(next_cond_lst, qn("p:cond"), attrib={
            "evt": "onNext",
            "delay": "0",
        })
        next_tgt = etree.SubElement(next_cond, qn("p:tgtEl"))
        etree.SubElement(next_tgt, qn("p:sldTgt"))
