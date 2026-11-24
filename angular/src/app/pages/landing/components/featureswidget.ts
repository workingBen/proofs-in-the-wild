import { Component } from '@angular/core';

interface Feature {
    title: string;
    text: string;
    icon: string;
    tile: string;
}

@Component({
    selector: 'features-widget',
    standalone: true,
    template: ` <div id="features" class="py-6 px-6 lg:px-20 mt-8 mx-0 lg:mx-20">
        <div class="grid grid-cols-12 gap-4 justify-center">
            <div class="col-span-12 text-center mt-20 mb-6">
                <div class="text-surface-900 dark:text-surface-0 font-normal mb-2 text-4xl">Marvelous Features</div>
                <span class="text-muted-color text-2xl">Placerat in egestas erat...</span>
            </div>

            @for (feature of features; track feature.title) {
                <div class="col-span-12 md:col-span-6 lg:col-span-4">
                    <div class="flex gap-4 h-full p-5 rounded-xl border border-surface-200 dark:border-surface-700 bg-surface-0 dark:bg-surface-900">
                        <div class="flex items-center justify-center shrink-0 size-12 rounded-[10px]" [class]="feature.tile">
                            <i class="pi pi-fw text-2xl!" [class]="feature.icon"></i>
                        </div>
                        <div>
                            <div class="text-surface-900 dark:text-surface-0 text-lg font-bold mb-1">{{ feature.title }}</div>
                            <p class="m-0 text-base leading-snug text-surface-600 dark:text-surface-200">{{ feature.text }}</p>
                        </div>
                    </div>
                </div>
            }

            <div
                class="col-span-12 mt-20 mb-20 p-2 md:p-20"
                style="border-radius: 20px; background: linear-gradient(0deg, rgba(255, 255, 255, 0.6), rgba(255, 255, 255, 0.6)), radial-gradient(77.36% 256.97% at 77.36% 57.52%, #efe1af 0%, #c3dcfa 100%)"
            >
                <div class="flex flex-col justify-center items-center text-center px-4 py-4 md:py-0">
                    <div class="text-gray-900 mb-2 text-3xl font-semibold">Joséphine Miller</div>
                    <span class="text-gray-600 text-2xl">Peak Interactive</span>
                    <p class="text-gray-900 sm:line-height-2 md:line-height-4 text-2xl mt-6" style="max-width: 800px">
                        “Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.”
                    </p>
                    <img src="/images/landing/peak-logo.svg" class="mt-6" alt="Company logo" />
                </div>
            </div>
        </div>
    </div>`
})
export class FeaturesWidget {
    features: Feature[] = [
        { title: 'Easy to Use', text: 'Posuere morbi leo urna molestie.', icon: 'pi-users text-yellow-700', tile: 'bg-yellow-200' },
        { title: 'Fresh Design', text: 'Semper risus in hendrerit.', icon: 'pi-palette text-cyan-700', tile: 'bg-cyan-200' },
        { title: 'Well Documented', text: 'Non arcu risus quis varius quam quisque.', icon: 'pi-map text-indigo-700', tile: 'bg-indigo-200' },
        { title: 'Responsive Layout', text: 'Nulla malesuada pellentesque elit.', icon: 'pi-id-card text-slate-700', tile: 'bg-slate-200' },
        { title: 'Clean Code', text: 'Condimentum lacinia quis vel eros.', icon: 'pi-star text-orange-700', tile: 'bg-orange-200' },
        { title: 'Dark Mode', text: 'Convallis tellus id interdum velit laoreet.', icon: 'pi-moon text-pink-700', tile: 'bg-pink-200' },
        { title: 'Ready to Use', text: 'Mauris sit amet massa vitae.', icon: 'pi-shopping-cart text-teal-700', tile: 'bg-teal-200' },
        { title: 'Modern Practices', text: 'Elementum nibh tellus molestie nunc non.', icon: 'pi-globe text-blue-700', tile: 'bg-blue-200' },
        { title: 'Privacy', text: 'Neque egestas congue quisque.', icon: 'pi-eye text-purple-700', tile: 'bg-purple-200' }
    ];
}
