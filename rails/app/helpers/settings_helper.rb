# frozen_string_literal: true

# Theme attributes for the <html> tag. The original starter read these from a
# database-backed AppSettings model; these are its defaults (config/app_settings.yml
# in the original).
module SettingsHelper
  def color_mode
    "light"
  end

  def theme_base
    "neutral"
  end

  def theme_font
    "monospace"
  end

  def primary_color
    "blue"
  end

  def corner_radius
    "1"
  end
end
