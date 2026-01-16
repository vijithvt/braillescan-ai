import React, { useRef } from 'react';
import { Upload, Camera, X, Plus } from 'lucide-react';

interface ImageUploaderProps {
    images: string[];
    onChange: (images: string[]) => void;
}

export const ImageUploader: React.FC<ImageUploaderProps> = ({ images, onChange }) => {
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = Array.from(e.target.files || []);
        files.forEach(file => {
            const reader = new FileReader();
            reader.onloadend = () => {
                onChange([...images, reader.result as string]);
            };
            reader.readAsDataURL(file);
        });
    };

    const removeImage = (index: number) => {
        const newImages = [...images];
        newImages.splice(index, 1);
        onChange(newImages);
    };

    return (
        <div className="image-uploader">
            <div className="images-grid" style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(120px, 1fr))',
                gap: '1rem',
                marginBottom: '1.5rem'
            }}>
                {images.map((img, idx) => (
                    <div key={idx} className="image-preview" style={{
                        position: 'relative',
                        aspectRatio: '1/1',
                        borderRadius: '0.75rem',
                        overflow: 'hidden',
                        border: '1px solid var(--glass-border)'
                    }}>
                        <img src={img} alt={`Braille Page ${idx + 1}`} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                        <button
                            onClick={() => removeImage(idx)}
                            style={{
                                position: 'absolute',
                                top: '5px',
                                right: '5px',
                                padding: '4px',
                                background: 'rgba(0,0,0,0.5)',
                                borderRadius: '50%'
                            }}
                            aria-label="Remove image"
                        >
                            <X size={14} />
                        </button>
                        <div style={{ position: 'absolute', bottom: '0', left: '0', right: '0', background: 'rgba(0,0,0,0.5)', fontSize: '10px', textAlign: 'center', padding: '2px' }}>
                            Page {idx + 1}
                        </div>
                    </div>
                ))}

                <button
                    onClick={() => fileInputRef.current?.click()}
                    style={{
                        aspectRatio: '1/1',
                        background: 'var(--glass-bg)',
                        border: '2px dashed var(--glass-border)',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '0.5rem',
                        padding: '1rem'
                    }}
                    aria-label="Add image"
                >
                    <Plus size={24} color="var(--primary)" />
                    <span style={{ fontSize: '12px' }}>Add Page</span>
                </button>
            </div>

            <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileChange}
                multiple
                accept="image/*"
                style={{ display: 'none' }}
            />

            <div style={{ display: 'flex', gap: '1rem' }}>
                <button
                    className="secondary"
                    style={{ flex: 1 }}
                    onClick={() => fileInputRef.current?.click()}
                >
                    <Upload size={18} />
                    Upload Files
                </button>
                <button
                    className="secondary"
                    style={{ flex: 1 }}
                    onClick={() => {
                        // Camera capture logic would go here
                        // For now, it just triggers file input (mobile browsers will offer camera)
                        fileInputRef.current?.setAttribute('capture', 'environment');
                        fileInputRef.current?.click();
                    }}
                >
                    <Camera size={18} />
                    Camera
                </button>
            </div>
        </div>
    );
};
