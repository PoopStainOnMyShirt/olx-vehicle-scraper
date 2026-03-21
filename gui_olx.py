import os
import csv
import threading
import json
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from direct_url import run_scrape_for_term
from db_manager import init_db, get_all_searches, get_listings_by_search, filter_listings, get_listing_by_id, get_raw_data_by_search


def populate_table_from_data(table, data):
    # Clear existing rows
    for row in table.get_children():
        table.delete(row)
    
    if not isinstance(data, list):
        return  # Only handle lists of dicts
    
    columns = ['id', 'user_name', 'description', 'created_at', 'title', 'car_body_type', 'ad_id', 'display', 'is_business']
    for item in data:
        if isinstance(item, dict):
            row_values = []
            for col in columns:
                if col == 'display':
                    # Extract display from price_display field
                    value = item.get('price_display', 'N/A')
                else:
                    value = item.get(col, '')
                row_values.append(str(value))
            table.insert('', tk.END, values=row_values)


def show_listings_for_search(table, search_id):
    try:
        listings = get_listings_by_search(search_id)
    except Exception as e:
        messagebox.showerror('Database error', str(e))
        return

    populate_table_from_data(table, listings)


def search_and_load(term, status_label, data_table, search_listbox):
    if not term.strip():
        messagebox.showwarning('Input required', 'Please enter a search term')
        return

    def worker():
        status_label.config(text='Scraping... (this may take some time)')
        try:
            result = run_scrape_for_term(term)
            status_label.config(text=f"Done: {result['count']} items")
            
            # Refresh search list
            search_listbox.delete(0, tk.END)
            searches = get_all_searches()
            for search_id, search_term, created_at in searches:
                search_listbox.insert(tk.END, f"{search_term} ({created_at})")

            # Load and display results
            if result['search_id']:
                show_listings_for_search(data_table, result['search_id'])
        except Exception as e:
            status_label.config(text='Error')
            messagebox.showerror('Scrape failed', str(e))

    threading.Thread(target=worker, daemon=True).start()


def build_gui():
    init_db()
    
    root = tk.Tk()
    root.title('OLX Search GUI')
    root.geometry('1400x750')

    frame = ttk.Frame(root, padding='12')
    frame.pack(fill='both', expand=True)

    search_frame = ttk.Frame(frame)
    search_frame.pack(fill='x', pady=8)

    ttk.Label(search_frame, text='Search term:').grid(row=0, column=0, sticky='w')
    term_var = tk.StringVar(value='Alto K10')
    term_entry = ttk.Entry(search_frame, textvariable=term_var, width=40)
    term_entry.grid(row=0, column=1, padx=8)

    status_label = ttk.Label(frame, text='Ready')
    status_label.pack(anchor='w')

    # Filter and Sort Frame
    filter_frame = ttk.LabelFrame(frame, text='Filters & Sort', padding='8')
    filter_frame.pack(fill='x', pady=8)

    ttk.Label(filter_frame, text='Title:').grid(row=0, column=0, sticky='w', padx=4)
    title_filter = ttk.Entry(filter_frame, width=20)
    title_filter.grid(row=0, column=1, padx=4)

    ttk.Label(filter_frame, text='Min Price:').grid(row=0, column=2, sticky='w', padx=4)
    min_price_filter = ttk.Entry(filter_frame, width=12)
    min_price_filter.grid(row=0, column=3, padx=4)

    ttk.Label(filter_frame, text='Max Price:').grid(row=0, column=4, sticky='w', padx=4)
    max_price_filter = ttk.Entry(filter_frame, width=12)
    max_price_filter.grid(row=0, column=5, padx=4)

    ttk.Label(filter_frame, text='Location:').grid(row=1, column=0, sticky='w', padx=4)
    location_filter = ttk.Entry(filter_frame, width=20)
    location_filter.grid(row=1, column=1, padx=4)

    ttk.Label(filter_frame, text='Body Type:').grid(row=1, column=2, sticky='w', padx=4)
    body_type_var = tk.StringVar(value='')
    body_type_combo = ttk.Combobox(filter_frame, textvariable=body_type_var, width=15, values=['', 'Hatchback', 'Sedan', 'SUV', 'MUV', 'Coupe'])
    body_type_combo.grid(row=1, column=3, padx=4)

    ttk.Label(filter_frame, text='Sort by:').grid(row=1, column=4, sticky='w', padx=4)
    sort_var = tk.StringVar(value='created_at')
    sort_combo = ttk.Combobox(filter_frame, textvariable=sort_var, width=15, values=['created_at', 'price_value', 'title', 'location'])
    sort_combo.grid(row=1, column=5, padx=4)

    sort_order_var = tk.StringVar(value='DESC')
    sort_order_combo = ttk.Combobox(filter_frame, textvariable=sort_order_var, width=6, values=['ASC', 'DESC'])
    sort_order_combo.grid(row=1, column=6, padx=4)

    # Table for parsed data
    columns = ['id', 'user_name', 'description', 'created_at', 'title', 'car_body_type', 'ad_id', 'display', 'is_business']
    data_table = ttk.Treeview(frame, columns=columns, show='headings', height=20)
    for col in columns:
        data_table.heading(col, text=col)
        data_table.column(col, width=120, anchor='w')
    data_table.pack(side='right', fill='both', expand=True, padx=8)

    def on_row_double_click(event):
        item = data_table.selection()[0]
        if not item:
            return
        
        # Get the row values
        values = data_table.item(item, 'values')
        listing_id = values[0]  # First column is 'id'
        
        # Fetch full listing details
        listing = get_listing_by_id(listing_id)
        if listing:
            try:
                ad_id = listing.get('ad_id')
                title = listing.get('title', 'item')
                
                # Construct OLX URL
                if ad_id:
                    # Format: https://www.olx.in/item/{slug}-iid-{ad_id}
                    # Create slug from title: lowercase, replace spaces with dashes
                    slug = title.lower().replace(' ', '-')[:50]  # Limit slug length
                    url = f"https://www.olx.in/item/{slug}-iid-{ad_id}"
                    webbrowser.open(url)
                else:
                    messagebox.showwarning('No ad_id', 'Cannot construct URL without ad_id')
            except Exception as e:
                messagebox.showerror('Error', f'Could not open URL: {str(e)}')
        else:
            messagebox.showwarning('No data', 'Could not find listing details')

    data_table.bind('<Double-1>', on_row_double_click)

    list_frame = ttk.Frame(frame)
    list_frame.pack(side='left', fill='y')

    ttk.Label(list_frame, text='Previous searches:').pack(anchor='w')
    search_listbox = tk.Listbox(list_frame, height=20)
    search_listbox.pack(fill='y', padx=4, pady=4)

    # Load initial searches
    searches = get_all_searches()
    for search_id, search_term, created_at in searches:
        search_listbox.insert(tk.END, f"{search_term} ({created_at})")

    current_search_id = tk.IntVar(value=-1)

    def apply_filters():
        if current_search_id.get() == -1:
            messagebox.showwarning('No search', 'Please select a search first')
            return

        filters = {
            'title': title_filter.get() or None,
            'min_price': min_price_filter.get() or None,
            'max_price': max_price_filter.get() or None,
            'location': location_filter.get() or None,
            'car_body_type': body_type_var.get() or None,
        }
        
        try:
            listings = filter_listings(current_search_id.get(), filters=filters, sort_by=sort_var.get(), sort_order=sort_order_var.get())
            populate_table_from_data(data_table, listings)
        except Exception as e:
            messagebox.showerror('Filter error', str(e))

    def on_search_select(event):
        sel = event.widget.curselection()
        if not sel:
            return
        index = sel[0]
        searches = get_all_searches()
        if index < len(searches):
            search_id, _, _ = searches[index]
            current_search_id.set(search_id)
            show_listings_for_search(data_table, search_id)
            # Clear filters when switching searches
            title_filter.delete(0, tk.END)
            min_price_filter.delete(0, tk.END)
            max_price_filter.delete(0, tk.END)
            location_filter.delete(0, tk.END)
            body_type_var.set('')
            sort_var.set('created_at')
            sort_order_var.set('DESC')

    search_listbox.bind('<<ListboxSelect>>', on_search_select)

    def dump_json():
        if current_search_id.get() == -1:
            messagebox.showwarning('No search', 'Please select a search first')
            return
        try:
            raw = get_raw_data_by_search(current_search_id.get())
            searches = get_all_searches()
            search_term = next((t for sid, t, _ in searches if sid == current_search_id.get()), 'unknown')
            dump_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jsondumps')
            os.makedirs(dump_dir, exist_ok=True)
            import datetime
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_term = ''.join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in search_term).strip().replace(' ', '_')
            filename = os.path.join(dump_dir, f'{safe_term}_{timestamp}.json')
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(raw, f, ensure_ascii=False, indent=2)
            messagebox.showinfo('Dump complete', f'Saved {len(raw)} listings to:\n{filename}')
        except Exception as e:
            messagebox.showerror('Dump failed', str(e))

    def export_csv():
        rows = data_table.get_children()
        if not rows:
            messagebox.showwarning('No data', 'The table is empty — nothing to export')
            return
        try:
            searches = get_all_searches()
            search_term = next((t for sid, t, _ in searches if sid == current_search_id.get()), 'unknown')
            dump_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'csvdumps')
            os.makedirs(dump_dir, exist_ok=True)
            import datetime
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_term = ''.join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in search_term).strip().replace(' ', '_')
            filename = os.path.join(dump_dir, f'{safe_term}_{timestamp}.csv')
            col_names = ['id', 'user_name', 'description', 'created_at', 'title', 'car_body_type', 'ad_id', 'display', 'is_business']
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(col_names)
                for row in rows:
                    writer.writerow(data_table.item(row, 'values'))
            messagebox.showinfo('Export complete', f'Saved {len(rows)} rows to:\n{filename}')
        except Exception as e:
            messagebox.showerror('Export failed', str(e))

    ttk.Button(search_frame, text='Search & Scrape', command=lambda: search_and_load(term_var.get(), status_label, data_table, search_listbox)).grid(row=0, column=2, padx=8)
    ttk.Button(search_frame, text='Dump JSON', command=dump_json).grid(row=0, column=3, padx=8)
    ttk.Button(search_frame, text='Export CSV', command=export_csv).grid(row=0, column=4, padx=8)
    ttk.Button(filter_frame, text='Apply Filters', command=apply_filters).grid(row=2, column=0, columnspan=7, pady=8)

    root.mainloop()


if __name__ == '__main__':
    build_gui()
