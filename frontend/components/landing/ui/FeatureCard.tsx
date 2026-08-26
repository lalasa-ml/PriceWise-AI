"use client";

import React from "react";
import { LucideIcon } from "lucide-react";

interface FeatureCardProps {
  icon: LucideIcon;
  title: string;
  description: string;
}

export default function FeatureCard({
  icon: Icon,
  title,
  description,
}: FeatureCardProps) {
  return (
    <div
      className="
        group
        rounded-3xl
        border
        border-gray-200
        bg-white
        p-8
        shadow-sm
        transition-all
        duration-300
        hover:-translate-y-2
        hover:border-blue-200
        hover:shadow-2xl
      "
    >
      {/* Icon */}
      <div
        className="
          mb-6
          flex
          h-14
          w-14
          items-center
          justify-center
          rounded-2xl
          bg-blue-100
          transition-all
          duration-300
          group-hover:bg-blue-600
        "
      >
        <Icon
          className="
            h-7
            w-7
            text-blue-600
            transition-colors
            duration-300
            group-hover:text-white
          "
        />
      </div>

      {/* Title */}
      <h3 className="mb-3 text-xl font-bold text-gray-900">
        {title}
      </h3>

      {/* Description */}
      <p className="leading-7 text-gray-600">
        {description}
      </p>
    </div>
  );
}