import React, { useEffect, useLayoutEffect, useState } from "react";
import { createPortal } from "react-dom";

interface Props {
  open: boolean;
  anchorRef: React.RefObject<HTMLElement | null>;
  onClose: () => void;
  align?: "left" | "right";
  minWidth?: number;
  matchAnchorWidth?: boolean;
  className?: string;
  zIndex?: number;
  children: React.ReactNode;
}

/** Renders any floating dropdown in document.body so backdrop-filter/overflow ancestors can NEVER clip or bury it. */
export const PortalMenu: React.FC<Props> = ({
  open,
  anchorRef,
  onClose,
  align = "left",
  minWidth = 240,
  matchAnchorWidth = false,
  className = "glass-dropdown-portal",
  zIndex = 2450,
  children,
}) => {
  const [style, setStyle] = useState<React.CSSProperties>({ visibility: "hidden" });
  const menuRef = React.useRef<HTMLDivElement>(null);

  const updatePos = React.useCallback(() => {
    const el = anchorRef.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const width = matchAnchorWidth ? Math.max(minWidth, r.width) : minWidth;
    const maxW = window.innerWidth - 20;
    const finalW = Math.min(width, maxW);
    let left = align === "right" ? r.right - finalW : r.left;
    left = Math.max(10, Math.min(window.innerWidth - finalW - 10, left));

    const spaceBelow = window.innerHeight - r.bottom - 14;
    const spaceAbove = r.top - 14;
    const placeAbove = spaceBelow < 180 && spaceAbove > spaceBelow;

    setStyle({
      position: "fixed",
      left,
      width: finalW,
      ...(placeAbove
        ? { bottom: window.innerHeight - r.top + 6, maxHeight: Math.min(340, spaceAbove) }
        : { top: r.bottom + 6, maxHeight: Math.min(340, Math.max(140, spaceBelow)) }),
      overflowY: "auto",
      zIndex,
      visibility: "visible",
    });
  }, [anchorRef, align, minWidth, matchAnchorWidth, zIndex]);

  useLayoutEffect(() => {
    if (!open) return;
    updatePos();
    const onResize = () => updatePos();
    window.addEventListener("resize", onResize);
    window.addEventListener("scroll", onResize, true);
    return () => {
      window.removeEventListener("resize", onResize);
      window.removeEventListener("scroll", onResize, true);
    };
  }, [open, updatePos]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    const onDown = (e: MouseEvent) => {
      const target = e.target as Node;
      if (
        menuRef.current && !menuRef.current.contains(target) &&
        (!anchorRef.current || !anchorRef.current.contains(target))
      ) {
        onClose();
      }
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onDown);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onDown);
    };
  }, [open, onClose, anchorRef]);

  if (!open) return null;
  return createPortal(
    <div ref={menuRef} className={className} style={style}>
      {children}
    </div>,
    document.body,
  );
};
