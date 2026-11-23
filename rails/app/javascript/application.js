// Configure your import map in config/importmap.rb. Read more: https://github.com/rails/importmap-rails
import "@hotwired/turbo-rails"
import "controllers"
import { tabler, bootstrap } from "@tabler/core"

window.tabler = tabler
window.bootstrap = bootstrap

Turbo.session.drive = false
