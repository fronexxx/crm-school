import {useSearchParams} from "react-router-dom";
import {useForm, useWatch} from "react-hook-form";
import {useEffect, useRef, useState} from "react";
import {ordersService} from "../../services/ordersService";
import './Filter.css';
import {FiFile, FiRefreshCcw} from "react-icons/fi";
import {useRequest} from "../../hooks/useRequest";
import {downloadFile} from "../../utils/downloadFile";


const FILTER_KEYS = [
    'name', 'surname', 'email', 'phone', 'age', 'course', 'course_format',
    'course_type', 'status', 'group', 'start_date', 'end_date',
];

const readFilters = (params) => ({
    ...Object.fromEntries(FILTER_KEYS.map(key => [key, params.get(key) ?? ''])),
    my: params.get('my') === 'true',
});

const FilterComponent = ({groups}) => {
    const [searchParams, setSearchParams] = useSearchParams();
    const [choices, setChoices] = useState(null);
    const [exporting, setExporting] = useState(false);
    const {run, error} = useRequest();

    const {register, control, reset, getValues} = useForm({
        defaultValues: readFilters(searchParams),
    });
    const filters = useWatch({control});

    const paramsRef = useRef(searchParams);
    paramsRef.current = searchParams;

    const timerRef = useRef(null);
    const pageAtStartRef = useRef(null);
    const syncedRef = useRef(JSON.stringify(readFilters(searchParams)));

    const applyFilters = () => {
        if (!timerRef.current) {
            pageAtStartRef.current = paramsRef.current.get('page');
        }
        clearTimeout(timerRef.current);

        timerRef.current = setTimeout(() => {
            timerRef.current = null;

            const values = getValues();
            const params = new URLSearchParams(paramsRef.current);

            FILTER_KEYS.forEach(key => {
                const value = String(values[key] ?? '').trim();
                if (value) params.set(key, value);
                else params.delete(key);
            });

            if (values.my) params.set('my', 'true');
            else params.delete('my');

            if (params.toString() === paramsRef.current.toString()) return;

            if (params.get('page') === pageAtStartRef.current) {
                params.delete('page');
            }

            syncedRef.current = JSON.stringify(readFilters(params));
            setSearchParams(params);
        }, 800);
    };

    useEffect(() => {
        const serialized = JSON.stringify(readFilters(searchParams));

        if (serialized === syncedRef.current) return;

        syncedRef.current = serialized;
        clearTimeout(timerRef.current);
        timerRef.current = null;
        reset(readFilters(searchParams));
    }, [searchParams, reset]);

    useEffect(() => {
        ordersService.getOrderChoices().then(value => setChoices(value));
    }, []);

    useEffect(() => {
        if (choices) {
            syncedRef.current = JSON.stringify(readFilters(paramsRef.current));
            reset(readFilters(paramsRef.current));
        }
    }, [choices, groups, reset]);

    useEffect(() => () => clearTimeout(timerRef.current), []);

    const handleExport = async () => {
        setExporting(true);
        const blob = await run(() => ordersService.exportExcel(Object.fromEntries(paramsRef.current)));
        setExporting(false);

        if (blob) downloadFile(blob, 'orders.xlsx');
    };

    return (
        <div className="orders-filters" onChange={applyFilters}>
            <form className="orders-filters-form">
                <input className="orders-filter-input" type="text" {...register('name')} placeholder="Name"/>
                <input className="orders-filter-input" type="text" {...register('surname')} placeholder="Surname"/>
                <input className="orders-filter-input" type="text" {...register('email')} placeholder="Email"/>
                <input className="orders-filter-input" type="text" {...register('phone')} placeholder="Phone"/>
                <input className="orders-filter-input" type="text" {...register('age')} placeholder="Age"/>
                <select className="orders-filter-select" {...register('course')}>
                    <option value="">All Courses</option>
                    {choices?.courses.map(course => (
                        <option key={course.value} value={course.value}>{course.label}</option>
                    ))}
                </select>

                <select className="orders-filter-select" {...register('course_format')}>
                    <option value="">All Course Formats</option>
                    {choices?.course_formats.map(course_format => (
                        <option key={course_format.value} value={course_format.value}>{course_format.label}</option>
                    ))}
                </select>

                <select className="orders-filter-select" {...register('course_type')}>
                    <option value="">All Course Types</option>
                    {choices?.course_types.map(course_type => (
                        <option key={course_type.value} value={course_type.value}>{course_type.label}</option>
                    ))}
                </select>

                <select className="orders-filter-select" {...register('status')}>
                    <option value="">All Statuses</option>
                    {choices?.statuses.map(status => (
                        <option key={status.value} value={status.value}>{status.label}</option>
                    ))}
                </select>

                <select className="orders-filter-select" {...register('group')}>
                    <option value="">All Groups</option>
                    {groups.map(group => (
                        <option key={group.id} value={group.id}>{group.name}</option>
                    ))}
                </select>

                <input
                    className="orders-filter-input"
                    type={filters.start_date ? "date" : "text"}
                    placeholder="Start date"
                    onFocus={(e) => e.target.type = 'date'}
                    onBlur={(e) => {
                        if (!e.target.value) e.target.type = 'text';
                    }}
                    {...register('start_date')}
                />

                <input
                    className="orders-filter-input"
                    type={filters.end_date ? "date" : "text"}
                    placeholder="End date"
                    onFocus={(e) => e.target.type = 'date'}
                    onBlur={(e) => {
                        if (!e.target.value) e.target.type = 'text';
                    }}
                    {...register('end_date')}
                />

                <div className="orders-filter-right-group">
                    <label className="orders-filter-checkbox" htmlFor="my-order">
                        <input id="my-order" type="checkbox" {...register('my')}/>
                        <span>My</span>
                    </label>

                    <div className="orders-filter-actions">
                        <button className="orders-filter-button orders-filter-button--reset" type="button" title="reload page" onClick={() => {
                            window.location.reload();
                        }}>
                            <FiRefreshCcw/>
                        </button>

                        <button className="orders-filter-button" type="button" title="Convert to excel" disabled={exporting} onClick={handleExport}>
                            <FiFile/>
                        </button>
                    </div>
                </div>
            </form>
            {error && <p className="orders-filter-error">{error}</p>}
        </div>
    );
};

export default FilterComponent;