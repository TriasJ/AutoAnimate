"""Inject <p:timing> lxml elements into python-pptx Slide XML trees."""

from __future__ import annotations

from lxml import etree

from autoanimate.constants import qn


class TimingInjector:
    """Injects a ``<p:timing>`` element into a slide's XML tree.

    The ``<p:timing>`` element is placed after ``<p:transition>`` and before
    ``<p:extLst>`` within the ``<p:sld>`` root, matching the schema-mandated
    sequence order.
    """

    _TIMING_TAG = qn("p:timing")
    _EXTLST_TAG = qn("p:extLst")
    _CTN_TAG = qn("p:cTn")
    _SEQ_TAG = qn("p:seq")
    _PAR_TAG = qn("p:par")
    _CHILD_TN_LST_TAG = qn("p:childTnLst")
    _TN_LST_TAG = qn("p:tnLst")

    def inject(
        self,
        slide,
        timing_element: etree._Element,
        merge: bool = False,
    ) -> None:
        """Insert a timing element into the slide XML.

        Args:
            slide: A python-pptx ``Slide`` object.
            timing_element: An lxml ``<p:timing>`` element to inject.
            merge: If ``True``, append new click groups to an existing
                ``mainSeq`` rather than replacing the entire timing tree.
                If ``False`` (default), any existing ``<p:timing>`` is removed
                and replaced with *timing_element*.
        """
        sld = slide._element  # the <p:sld> lxml element

        existing_timing = sld.find(self._TIMING_TAG)

        if merge and existing_timing is not None:
            self._merge_into_existing(existing_timing, timing_element)
        else:
            self._replace_timing(sld, timing_element)

    # ------------------------------------------------------------------
    # Replace mode
    # ------------------------------------------------------------------

    def _replace_timing(
        self,
        sld: etree._Element,
        timing_element: etree._Element,
    ) -> None:
        """Remove any existing ``<p:timing>`` and insert the new one."""
        # Remove existing timing element if present.
        existing = sld.find(self._TIMING_TAG)
        if existing is not None:
            sld.remove(existing)

        # Determine the correct insertion point.  The schema order inside
        # <p:sld> is: cSld, clrMapOvr, transition, timing, extLst.
        # We insert immediately before <p:extLst> if it exists, otherwise
        # we append to the end of <p:sld>.
        ext_lst = sld.find(self._EXTLST_TAG)
        if ext_lst is not None:
            ext_lst.addprevious(timing_element)
        else:
            sld.append(timing_element)

    # ------------------------------------------------------------------
    # Merge mode
    # ------------------------------------------------------------------

    def _merge_into_existing(
        self,
        existing_timing: etree._Element,
        new_timing: etree._Element,
    ) -> None:
        """Append new click groups from *new_timing* into the existing mainSeq.

        New ``<p:par>`` (click-group) elements are appended to the existing
        ``mainSeq``'s ``<p:childTnLst>``.  All ``cTn/@id`` values in the
        incoming groups are renumbered so they continue from the highest id
        already present in the existing timing tree.
        """
        existing_main_seq_child = self._find_main_seq_child_tn_lst(
            existing_timing,
        )
        new_main_seq_child = self._find_main_seq_child_tn_lst(new_timing)

        if existing_main_seq_child is None or new_main_seq_child is None:
            # If the structure is unexpected, fall back to replace.
            parent = existing_timing.getparent()
            if parent is not None:
                self._replace_timing(parent, new_timing)
            return

        max_id = self._find_max_ctn_id(existing_timing)

        # Gather new click groups (direct <p:par> children).
        new_groups = list(new_main_seq_child.findall(self._PAR_TAG))

        # Renumber cTn ids in the new groups.
        self._renumber_ctn_ids(new_groups, start=max_id + 1)

        # Append each new click group to the existing mainSeq childTnLst.
        for group in new_groups:
            existing_main_seq_child.append(group)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _find_main_seq_child_tn_lst(
        self,
        timing: etree._Element,
    ) -> etree._Element | None:
        """Locate the ``<p:childTnLst>`` inside the ``mainSeq`` node.

        The expected path is::

            p:timing / p:tnLst / p:par / p:cTn[@nodeType='tmRoot']
                / p:childTnLst / p:seq / p:cTn[@nodeType='mainSeq']
                    / p:childTnLst
        """
        for ctn in timing.iter(self._CTN_TAG):
            if ctn.get("nodeType") == "mainSeq":
                child_tn_lst = ctn.find(self._CHILD_TN_LST_TAG)
                if child_tn_lst is not None:
                    return child_tn_lst
        return None

    @staticmethod
    def _find_max_ctn_id(element: etree._Element) -> int:
        """Return the highest ``cTn/@id`` integer found under *element*.

        Returns 0 if no ``cTn`` elements are found.
        """
        max_id = 0
        ctn_tag = qn("p:cTn")
        for ctn in element.iter(ctn_tag):
            raw = ctn.get("id")
            if raw is not None:
                try:
                    max_id = max(max_id, int(raw))
                except ValueError:
                    continue
        return max_id

    @staticmethod
    def _renumber_ctn_ids(
        elements: list[etree._Element],
        start: int,
    ) -> None:
        """Reassign all ``cTn/@id`` values under *elements* sequentially.

        The ids are assigned in document order beginning at *start*.
        """
        counter = start
        ctn_tag = qn("p:cTn")
        for root in elements:
            for ctn in root.iter(ctn_tag):
                if ctn.get("id") is not None:
                    ctn.set("id", str(counter))
                    counter += 1
